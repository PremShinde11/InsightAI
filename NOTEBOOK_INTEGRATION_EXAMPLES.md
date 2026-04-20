<!-- 
EXAMPLE: How to Integrate NotebookViewer.vue into Your App

This file shows different ways to use the NotebookViewer component 
in your Vue application structure.
-->

<!-- OPTION 1: Full Page Notebook (Simplest) -->

<!-- frontend/src/pages/NotebookPage.vue -->
<template>
  <div class="notebook-page">
    <NotebookViewer />
  </div>
</template>

<script setup>
import NotebookViewer from '../components/NotebookViewer.vue'
</script>

<style scoped>
.notebook-page {
  width: 100%;
  min-height: 100vh;
  background: #f5f5f7;
}
</style>

---

<!-- OPTION 2: Notebook in Dashboard Layout -->

<!-- frontend/src/App.jsx (React example) -->
import React, { useState } from 'react'
import NotebookViewer from './components/NotebookViewer.vue'

function App() {
  const [activeTab, setActiveTab] = useState('dashboard')

  return (
    <div className="app">
      <nav className="sidebar">
        <button 
          onClick={() => setActiveTab('dashboard')}
          className={activeTab === 'dashboard' ? 'active' : ''}
        >
          📊 Dashboard
        </button>
        <button 
          onClick={() => setActiveTab('notebook')}
          className={activeTab === 'notebook' ? 'active' : ''}
        >
          📝 Notebook
        </button>
        <button 
          onClick={() => setActiveTab('analytics')}
          className={activeTab === 'analytics' ? 'active' : ''}
        >
          📈 Analytics
        </button>
      </nav>

      <main className="content">
        {activeTab === 'dashboard' && <Dashboard />}
        {activeTab === 'notebook' && <NotebookViewer />}
        {activeTab === 'analytics' && <Analytics />}
      </main>
    </div>
  )
}

---

<!-- OPTION 3: Notebook with Two-Column Layout -->

<!-- frontend/src/pages/AnalysisPage.vue -->
<template>
  <div class="analysis-layout">
    <div class="sidebar">
      <h2>📊 Analysis Tools</h2>
      
      <div class="section">
        <h3>Quick Actions</h3>
        <button @click="runQuickAnalysis('load')">Load Data</button>
        <button @click="runQuickAnalysis('analyze')">Analyze</button>
        <button @click="runQuickAnalysis('preprocess')">Preprocess</button>
      </div>

      <div class="section">
        <h3>Available Datasets</h3>
        <ul>
          <li v-for="dataset in datasets" :key="dataset">
            📁 {{ dataset }}
          </li>
        </ul>
      </div>

      <div class="section">
        <h3>Recent Notebooks</h3>
        <ul>
          <li v-for="notebook in recentNotebooks" :key="notebook">
            📓 {{ notebook }}
          </li>
        </ul>
      </div>
    </div>

    <div className="main-content">
      <NotebookViewer ref="notebookRef" />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import NotebookViewer from '../components/NotebookViewer.vue'

const notebookRef = ref(null)
const datasets = ref(['financial_data.csv', 'market_trends.csv'])
const recentNotebooks = ref(['Analysis_001', 'EDA_002', 'Preprocessing_001'])

const runQuickAnalysis = (type) => {
  // Communicate with notebook component
  notebookRef.value?.quickAction(type)
}
</script>

<style scoped>
.analysis-layout {
  display: flex;
  height: 100vh;
}

.sidebar {
  width: 250px;
  background: white;
  border-right: 1px solid #ddd;
  padding: 20px;
  overflow-y: auto;
}

.section {
  margin-bottom: 30px;
}

.section h3 {
  font-size: 14px;
  text-transform: uppercase;
  color: #666;
  margin-bottom: 10px;
}

.section button {
  display: block;
  width: 100%;
  padding: 8px;
  margin-bottom: 5px;
  background: #f0f0f0;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.section button:hover {
  background: #e0e0e0;
}

.main-content {
  flex: 1;
  overflow: auto;
}
</style>

---

<!-- OPTION 4: Notebook Component with Props & Events -->

<!-- frontend/src/components/NotebookWrapper.vue -->
<template>
  <div class="notebook-wrapper">
    <div v-if="showHeader" class="header">
      <h1>{{ title }}</h1>
      <div class="controls">
        <button @click="$emit('save')">💾 Save</button>
        <button @click="$emit('share')">📤 Share</button>
        <button @click="$emit('export')">📥 Export</button>
      </div>
    </div>

    <NotebookViewer 
      :initialCode="initialCode"
      @notebook-init="onNotebookInit"
      @code-executed="onCodeExecuted"
      @error="onError"
    />
  </div>
</template>

<script setup>
import { defineProps, defineEmits } from 'vue'
import NotebookViewer from './NotebookViewer.vue'

defineProps({
  title: {
    type: String,
    default: 'Data Analysis Notebook'
  },
  showHeader: {
    type: Boolean,
    default: true
  },
  initialCode: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['save', 'share', 'export', 'notebook-init', 'code-executed', 'error'])

const onNotebookInit = (sessionId) => {
  console.log('Notebook initialized:', sessionId)
  emit('notebook-init', sessionId)
}

const onCodeExecuted = (result) => {
  console.log('Code executed:', result)
  emit('code-executed', result)
}

const onError = (error) => {
  console.error('Notebook error:', error)
  emit('error', error)
}
</script>

---

<!-- OPTION 5: Integration with Existing Analytics Dashboard -->

<!-- frontend/src/App.jsx -->
import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import NotebookPage from './pages/NotebookPage'
import ReportsPage from './pages/ReportsPage'

function App() {
  return (
    <Router>
      <div className="app-container">
        <Sidebar />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/notebook" element={<NotebookPage />} />
            <Route path="/reports" element={<ReportsPage />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

// frontend/src/pages/NotebookPage.jsx
import NotebookViewer from '../components/NotebookViewer.vue'

export default function NotebookPage() {
  return (
    <div className="notebook-page">
      <NotebookViewer />
    </div>
  )
}

---

<!-- OPTION 6: Notebook with Custom Styling -->

<!-- frontend/src/pages/ThemedNotebook.vue -->
<template>
  <div class="themed-notebook" :class="theme">
    <NotebookViewer />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import NotebookViewer from '../components/NotebookViewer.vue'

const theme = ref('light')  // or 'dark'
</script>

<style scoped>
.themed-notebook {
  --primary-color: #007bff;
  --success-color: #28a745;
  --error-color: #dc3545;
  --bg-color: #f5f5f7;
}

.themed-notebook.dark {
  --primary-color: #4a90e2;
  --success-color: #52c41a;
  --error-color: #f5222d;
  --bg-color: #1f1f1f;
}

.themed-notebook {
  background: var(--bg-color);
  color: var(--text-color);
}
</style>

---

<!-- OPTION 7: Using Notebook in Your Routing Structure -->

<!-- frontend/src/router/index.js (Vue Router) -->
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: () => import('../pages/Dashboard.vue')
  },
  {
    path: '/notebook',
    name: 'Notebook',
    component: () => import('../pages/NotebookPage.vue'),
    meta: { title: 'Data Analysis Notebook' }
  },
  {
    path: '/analytics',
    name: 'Analytics',
    component: () => import('../pages/Analytics.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router

---

<!-- OPTION 8: Full App.jsx Example (React) -->
import React, { useState } from 'react'
import './App.css'
import Navbar from './components/Navbar'
import Sidebar from './components/Sidebar'
import Dashboard from './pages/Dashboard'
import NotebookViewer from './components/NotebookViewer'  // Vue component used in React
import Analytics from './pages/Analytics'

function App() {
  const [currentPage, setCurrentPage] = useState('dashboard')

  const renderPage = () => {
    switch (currentPage) {
      case 'notebook':
        return <NotebookViewer />
      case 'analytics':
        return <Analytics />
      default:
        return <Dashboard />
    }
  }

  return (
    <div className="app">
      <Navbar />
      <div className="app-content">
        <Sidebar onNavigate={setCurrentPage} currentPage={currentPage} />
        <main className="main-content">
          {renderPage()}
        </main>
      </div>
    </div>
  )
}

export default App

---

<!-- STEP-BY-STEP: How to Add Notebook to Your App -->

**Step 1**: Ensure NotebookViewer.vue is in frontend/src/components/

**Step 2**: Import in your page/component:
```javascript
import NotebookViewer from '../components/NotebookViewer.vue'
```

**Step 3**: Add to your template/JSX:
```jsx
<NotebookViewer />
```

**Step 4**: Start your dev server:
```bash
npm run dev -- --host 0.0.0.0 --port 5173
```

**Step 5**: Navigate to your notebook page and click "Initialize"

Done! 🎉

---

<!-- ADVANCED: Custom Event Handling -->

<template>
  <div class="notebook-with-events">
    <NotebookViewer 
      @cellExecuted="handleCellExecuted"
      @cellError="handleCellError"
      @notebookReset="handleReset"
      ref="notebook"
    />
  </div>
</template>

<script setup>
const notebook = ref(null)

const handleCellExecuted = (result) => {
  console.log('Cell executed with result:', result)
  // Send to analytics
  fetch('/api/v1/analytics/log-execution', {
    method: 'POST',
    body: JSON.stringify(result)
  })
}

const handleCellError = (error) => {
  console.error('Cell error:', error)
  // Handle error notification
  showNotification('Error: ' + error.message, 'error')
}

const handleReset = () => {
  console.log('Notebook was reset')
  // Clear related state
}
</script>

---

That's it! Pick the option that works best for your app structure and you're ready to go! 🚀
