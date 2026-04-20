import os
import uuid
import pandas as pd
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.session import AnalysisSession
from ..schemas.upload import UploadResponse, ClassificationResult
from ..engine.classifier import data_classifier
from ..engine.preprocessor import preprocessor
from ..config import settings
from typing import List, Optional

router = APIRouter()

@router.post("/upload", response_model=UploadResponse)
async def upload_dataset(
    file: Optional[UploadFile] = File(None),
    files: Optional[List[UploadFile]] = File(None),
    db: Session = Depends(get_db)
):
    # Backward-compatible input handling: accept either "file" or "files" for single upload.
    if file is None and files:
        file = files[0]
    if file is None:
        raise HTTPException(status_code=422, detail="No file provided. Use form field 'file' or 'files'.")

    # 1. Validation
    if not file.filename.endswith(('.csv', '.json', '.xlsx', '.parquet')):
        raise HTTPException(status_code=400, detail="Unsupported file format.")

    # 2. Save file
    session_id = str(uuid.uuid4())
    file_ext = os.path.splitext(file.filename)[1]
    file_path = os.path.join(settings.DATA_DIR, f"{session_id}{file_ext}")
    
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)

    # 3. Read DataFrame
    try:
        if file_ext == '.csv':
            df = pd.read_csv(file_path)
        elif file_ext == '.json':
            df = pd.read_json(file_path)
        elif file_ext == '.xlsx':
            df = pd.read_excel(file_path)
        elif file_ext == '.parquet':
            df = pd.read_parquet(file_path)
        else:
            raise ValueError("Unsupported extension after validation.")
    except Exception as e:
        os.remove(file_path)
        raise HTTPException(status_code=400, detail=f"Failed to parse file: {str(e)}")

    # 4. Classify
    classification = await data_classifier.classify(df)

    # 5. Create Session in DB
    new_session = AnalysisSession(
        id=session_id,
        name=file.filename,
        file_path=file_path,
        file_size=len(content),
        row_count=len(df),
        col_count=len(df.columns),
        classification=classification.model_dump(),
        status="uploaded"
    )
    
    db.add(new_session)
    db.commit()
    db.refresh(new_session)

    return UploadResponse(
        session_id=session_id,
        filename=file.filename,
        row_count=len(df),
        col_count=len(df.columns),
        classification=classification
    )


@router.post("/upload/multi", response_model=UploadResponse)
async def upload_multiple_files(
    files: List[UploadFile] = File(...),
    merge_strategy: str = Query("concat", pattern="^(concat|join)$"),
    db: Session = Depends(get_db)
):
    """
    Upload and merge multiple CSV/JSON/Excel files.
    
    Query Parameters:
        merge_strategy: "concat" (default) or "join"
    """
    if not files or len(files) == 0:
        raise HTTPException(status_code=400, detail="No files provided")
    
    if len(files) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 files allowed")
    
    # 1. Validate and save all files
    saved_file_paths = []
    total_size = 0
    dataframes = []
    
    try:
        for file in files:
            # Validate file format
            if not file.filename.endswith(('.csv', '.json', '.xlsx', '.parquet')):
                raise HTTPException(status_code=400, detail=f"Unsupported file format: {file.filename}")
            
            # Save file
            file_ext = os.path.splitext(file.filename)[1]
            temp_session_id = str(uuid.uuid4())
            file_path = os.path.join(settings.DATA_DIR, f"{temp_session_id}{file_ext}")
            
            content = await file.read()
            with open(file_path, "wb") as buffer:
                buffer.write(content)
            
            saved_file_paths.append(file_path)
            total_size += len(content)
            
            # Read DataFrame
            try:
                if file_ext == '.csv':
                    df = pd.read_csv(file_path)
                elif file_ext == '.json':
                    df = pd.read_json(file_path)
                elif file_ext == '.xlsx':
                    df = pd.read_excel(file_path)
                elif file_ext == '.parquet':
                    df = pd.read_parquet(file_path)
                else:
                    raise ValueError("Unsupported extension after validation.")
                
                dataframes.append(df)
            except Exception as e:
                os.remove(file_path)
                raise HTTPException(status_code=400, detail=f"Failed to parse {file.filename}: {str(e)}")
        
        # 2. Validate total size (max 500MB combined)
        MAX_COMBINED_SIZE = 500 * 1024 * 1024  # 500MB
        if total_size > MAX_COMBINED_SIZE:
            raise HTTPException(
                status_code=413, 
                detail=f"Combined file size ({total_size / 1024 / 1024:.1f}MB) exceeds 500MB limit"
            )
        
        # 3. Merge dataframes
        merged_df, merge_metadata = await preprocessor.merge_dataframes(dataframes, merge_strategy)
        
        # 4. Create final session
        session_id = str(uuid.uuid4())
        merged_file_path = os.path.join(settings.DATA_DIR, f"{session_id}_merged.csv")
        merged_df.to_csv(merged_file_path, index=False)
        
        # 5. Classify merged dataset
        classification = await data_classifier.classify(merged_df)
        
        # 6. Create Session in DB
        file_names = ", ".join([f.filename for f in files])
        new_session = AnalysisSession(
            id=session_id,
            name=f"Merged: {file_names}",
            file_path=merged_file_path,
            files=[merged_file_path] + saved_file_paths,  # Store all file paths
            file_size=total_size,
            file_count=len(files),
            row_count=len(merged_df),
            col_count=len(merged_df.columns),
            merged_shape={"rows": len(merged_df), "cols": len(merged_df.columns)},
            merge_strategy=merge_strategy,
            classification=classification.model_dump(),
            status="uploaded"
        )
        
        db.add(new_session)
        db.commit()
        db.refresh(new_session)
        
        return UploadResponse(
            session_id=session_id,
            filename=f"Merged: {file_names}",
            row_count=len(merged_df),
            col_count=len(merged_df.columns),
            classification=classification
        )
    
    except HTTPException:
        # Clean up saved files on error
        for path in saved_file_paths:
            if os.path.exists(path):
                os.remove(path)
        raise
    except Exception as e:
        # Clean up saved files on unexpected error
        for path in saved_file_paths:
            if os.path.exists(path):
                os.remove(path)
        raise HTTPException(status_code=500, detail=f"Failed to merge files: {str(e)}")
