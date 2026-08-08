import React, { useState } from 'react';
import { 
  FileText, 
  Image as ImageIcon, 
  Mic, 
  Video, 
  ShieldAlert, 
  Sparkles, 
  Cpu, 
  Lock, 
  Activity, 
  Layers, 
  ExternalLink,
  CheckCircle,
  HelpCircle
} from 'lucide-react';

import TextAnalyzer from './components/TextAnalyzer';
import ImageAnalyzer from './components/ImageAnalyzer';
import AudioAnalyzer from './components/AudioAnalyzer';
import VideoAnalyzer from './components/VideoAnalyzer';

export default function App() {
  const [activeTab, setActiveTab] = useState('text');

  const tabs = [
    {
      id: 'text',
      label: 'Text Analysis',
      subtitle: 'Fact-Checking & NLP',
      icon: <FileText className="w-5 h-5" />,
      color: 'from-brand-500 to-cyan-400',
      badgeColor: 'bg-brand-500/10 text-brand-400 border-brand-500/30'
    },
    {
      id: 'image',
      label: 'Image Forgery',
      subtitle: 'ELA & Facial Artifacts',
      icon: <ImageIcon className="w-5 h-5" />,
      color: 'from-cyan-400 to-teal-400',
      badgeColor: 'bg-cyan-500/10 text-cyan-400 border-cyan-500/30'
    },
    {
      id: 'audio',
      label: 'Audio Cloning',
      subtitle: 'Voice & Spectrogram',
      icon: <Mic className="w-5 h-5" />,
      color: 'from-purple-500 to-pink-500',
      badgeColor: 'bg-purple-500/10 text-purple-400 border-purple-500/30'
    },
    {
      id: 'video',
      label: 'Video Deepfake',
      subtitle: 'Temporal & FaceSwap',
      icon: <Video className="w-5 h-5" />,
      color: 'from-rose-500 to-pink-500',
      badgeColor: 'bg-rose-500/10 text-rose-400 border-rose-500/30'
    }
  ];

  return (
    <div className="min-h-screen flex flex-col bg-dark-900 text-slate-100 relative">
      {/* Dynamic Background Glow Orbs */}
      <div className="fixed top-0 left-1/4 w-96 h-96 bg-brand-500/10 rounded-full filter blur-[120px] pointer-events-none" />
      <div className="fixed bottom-0 right-1/4 w-96 h-96 bg-purple-500/10 rounded-full filter blur-[140px] pointer-events-none" />

      {/* Top Header Navigation */}
      <header className="sticky top-0 z-50 glass-panel border-b border-slate-800/80 px-4 md:px-8 py-3.5">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          {/* Logo & Brand Name */}
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-gradient-to-tr from-brand-600 via-brand-500 to-purple-600 shadow-lg shadow-brand-500/20 text-slate-950 font-bold">
              <ShieldAlert className="w-6 h-6 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-xl font-extrabold tracking-tight text-white">
                  VeriFact <span className="gradient-text">AI</span>
                </h1>
                <span className="text-[10px] uppercase font-bold tracking-widest px-2 py-0.5 rounded-full bg-brand-500/10 text-brand-400 border border-brand-500/30">
                  v2.4 Live
                </span>
              </div>
              <p className="text-xs text-slate-400 hidden sm:block">
                Multimodal AI Fake News & Deepfake Detection Engine
              </p>
            </div>
          </div>

          {/* Model Status Indicators */}
          <div className="flex items-center gap-4 text-xs">
            <div className="hidden lg:flex items-center gap-2 bg-slate-900/80 px-3.5 py-1.5 rounded-xl border border-slate-800">
              <Cpu className="w-4 h-4 text-brand-400" />
              <span className="text-slate-400">Models:</span>
              <span className="font-semibold text-slate-200">Transformer + EfficientNet-B7</span>
            </div>

            <div className="flex items-center gap-2 bg-emerald-500/10 px-3 py-1.5 rounded-xl border border-emerald-500/30 text-emerald-400 font-medium">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span>Engine Ready</span>
            </div>
          </div>
        </div>
      </header>

      {/* Main Container */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 md:px-8 py-8 space-y-8 z-10">
        {/* Banner Hero Statement */}
        <div className="glass-panel rounded-3xl p-6 md:p-8 bg-gradient-to-br from-slate-900/90 via-slate-900/60 to-dark-900 border border-slate-800/80 shadow-2xl relative overflow-hidden">
          <div className="absolute top-0 right-0 p-8 opacity-10 pointer-events-none">
            <Sparkles className="w-64 h-64 text-brand-400" />
          </div>

          <div className="max-w-3xl space-y-3">
            <span className="text-xs font-semibold uppercase tracking-widest text-brand-400 flex items-center gap-1.5">
              <Activity className="w-4 h-4" />
              Deep Learning Verification Platform
            </span>
            <h2 className="text-2xl md:text-4xl font-extrabold text-white leading-tight">
              Detect Fake News & Synthetic Deepfake Media Across <span className="gradient-text">4 Modalities</span>
            </h2>
            <p className="text-sm md:text-base text-slate-300 leading-relaxed">
              Upload text articles, photographs, voice recordings, or video clips to run real-time forensic neural inspection for synthetic AI signatures, spatial manipulation, and factual discrepancies.
            </p>
          </div>
        </div>

        {/* 4 Interactive Modality Tabs */}
        <div className="space-y-6">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-4">
            {tabs.map((tab) => {
              const isActive = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`p-4 md:p-5 rounded-2xl border text-left transition-all duration-300 relative overflow-hidden flex flex-col justify-between group ${
                    isActive
                      ? 'bg-slate-800/90 border-brand-500/50 shadow-[0_4px_25px_rgba(6,182,212,0.15)] transform -translate-y-1'
                      : 'glass-panel hover:bg-slate-800/50 border-slate-800 hover:border-slate-700'
                  }`}
                >
                  {/* Top Bar Glow on Active */}
                  {isActive && (
                    <div className={`absolute top-0 left-0 right-0 h-1 bg-gradient-to-r ${tab.color}`} />
                  )}

                  <div className="flex items-center justify-between mb-3">
                    <div className={`p-2.5 rounded-xl transition ${
                      isActive ? 'bg-brand-500 text-slate-950 shadow-md shadow-brand-500/30' : 'bg-slate-800 text-slate-400 group-hover:text-slate-200'
                    }`}>
                      {tab.icon}
                    </div>

                    <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-md border uppercase tracking-wider ${tab.badgeColor}`}>
                      {tab.id}
                    </span>
                  </div>

                  <div>
                    <h3 className="text-base font-bold text-white group-hover:text-cyan-300 transition">
                      {tab.label}
                    </h3>
                    <p className="text-xs text-slate-400 mt-0.5">
                      {tab.subtitle}
                    </p>
                  </div>
                </button>
              );
            })}
          </div>

          {/* Active Tab View */}
          <div className="transition-all duration-500">
            {activeTab === 'text' && <TextAnalyzer />}
            {activeTab === 'image' && <ImageAnalyzer />}
            {activeTab === 'audio' && <AudioAnalyzer />}
            {activeTab === 'video' && <VideoAnalyzer />}
          </div>
        </div>
      </main>

      {/* Sleek Modern Footer */}
      <footer className="glass-panel border-t border-slate-800/80 py-6 px-4 md:px-8 mt-12 z-10">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4 text-xs text-slate-400">
          <div className="flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-brand-500" />
            <span className="font-semibold text-slate-300">VeriFact AI Forensics</span>
            <span>&copy; {new Date().getFullYear()} - Synthetic Media Defense System</span>
          </div>

          <div className="flex items-center gap-6">
            <span className="hover:text-slate-200 cursor-pointer transition">Privacy Policy</span>
            <span className="hover:text-slate-200 cursor-pointer transition">API Docs</span>
            <span className="hover:text-slate-200 cursor-pointer transition flex items-center gap-1">
              GitHub Repository <ExternalLink className="w-3 h-3" />
            </span>
          </div>
        </div>
      </footer>
    </div>
  );
}
