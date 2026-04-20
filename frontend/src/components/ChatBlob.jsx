import React from 'react';

export default function ChatBlob({ onExpand, unreadCount = 0 }) {
  return (
    <button
      onClick={onExpand}
      className="fixed bottom-6 right-6 w-14 h-14 rounded-full bg-gradient-to-r from-blue-600 to-blue-500 shadow-lg shadow-blue-500/40 hover:shadow-blue-500/60 hover:scale-110 transition-all flex items-center justify-center text-white z-50 group"
      title="Open chat"
    >
      <span className="text-xl">💬</span>
      {unreadCount > 0 && (
        <div className="absolute -top-1 -right-1 w-5 h-5 rounded-full bg-red-500 text-white text-[10px] font-black flex items-center justify-center">
          {unreadCount > 9 ? '9+' : unreadCount}
        </div>
      )}
    </button>
  );
}
