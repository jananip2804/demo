import React from 'react';
import { 
  CheckCircle, 
  AlertTriangle, 
  XCircle, 
  ShieldAlert, 
  Sparkles, 
  Download, 
  RefreshCw,
  Info,
  Layers,
  Activity,
  Award
} from 'lucide-react';

export default function AnalysisResultCard({ result, onReset, type }) {
  if (!result) return null;

  const {
    verdict, // 'AUTHENTIC' | 'SUSPICIOUS' | 'FAKE'
    confidence, // number (0-100)
    aiProbability, // number (0-100)
    summary,
    flags = [],
    metrics = [],
    details = {}
  } = result;

  const getVerdictBadge = () => {
    switch (verdict) {
      case 'AUTHENTIC':
        return {
          bg: 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400',
          icon: <CheckCircle className="w-6 h-6 text-emerald-400" />,
          label: 'Authentic / Real Media',
          glow: 'shadow-[0_0_20px_rgba(16,185,129,0.25)]'
        };
      case 'SUSPICIOUS':
        return {
          bg: 'bg-amber-500/10 border-amber-500/30 text-amber-400',
          icon: <AlertTriangle className="w-6 h-6 text-amber-400" />,
          label: 'Suspicious / Potential Manipulation',
          glow: 'shadow-[0_0_20px_rgba(245,158,11,0.25)]'
        };
      case 'FAKE':
      default:
        return {
          bg: 'bg-rose-500/10 border-rose-500/30 text-rose-400',
          icon: <XCircle className="w-6 h-6 text-rose-400" />,
          label: 'Deepfake / Generated Content Detected',
          glow: 'shadow-[0_0_20px_rgba(244,63,94,0.25)]'
        };
    }
  };

  const badge = getVerdictBadge();

  return (
    <div className={`glass-panel rounded-2xl p-6 md:p-8 space-y-6 animate-fadeIn ${badge.glow}`}>
      {/* Top Header & Verdict */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-6 border-b border-slate-800">
        <div className="flex items-center gap-4">
          <div className={`p-3 rounded-xl border ${badge.bg}`}>
            {badge.icon}
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-xs uppercase tracking-wider font-semibold text-slate-400">Analysis Verdict</span>
              <span className="text-xs px-2 py-0.5 rounded-full bg-slate-800 text-slate-300 border border-slate-700 capitalize">
                {type} Mode
              </span>
            </div>
            <h3 className="text-2xl font-bold text-white mt-0.5">{badge.label}</h3>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => alert(`Report downloaded for ${type} analysis (${result.verdict})`)}
            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-800/80 hover:bg-slate-700 text-slate-200 text-sm font-medium border border-slate-700 transition"
          >
            <Download className="w-4 h-4 text-brand-500" />
            <span>Export Report</span>
          </button>
          <button
            onClick={onReset}
            className="flex items-center gap-2 px-4 py-2 rounded-xl bg-brand-500/10 hover:bg-brand-500/20 text-brand-500 text-sm font-medium border border-brand-500/30 transition"
          >
            <RefreshCw className="w-4 h-4" />
            <span>Analyze Another</span>
          </button>
        </div>
      </div>

      {/* Main Score Meters */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Authenticity Score Meter */}
        <div className="bg-slate-900/60 rounded-xl p-5 border border-slate-800/80">
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm font-medium text-slate-300 flex items-center gap-1.5">
              <Award className="w-4 h-4 text-emerald-400" />
              Authenticity Confidence Score
            </span>
            <span className="text-xl font-extrabold text-white">{confidence}%</span>
          </div>
          <div className="w-full bg-slate-800 rounded-full h-3 overflow-hidden">
            <div 
              className={`h-full transition-all duration-1000 ${
                verdict === 'AUTHENTIC' ? 'bg-gradient-to-r from-emerald-500 to-teal-400' :
                verdict === 'SUSPICIOUS' ? 'bg-gradient-to-r from-amber-500 to-yellow-400' :
                'bg-gradient-to-r from-rose-500 to-red-400'
              }`}
              style={{ width: `${confidence}%` }}
            />
          </div>
          <p className="text-xs text-slate-400 mt-2">
            Higher score indicates higher reliability & human-origin validation.
          </p>
        </div>

        {/* Synthetic / AI Generated Meter */}
        <div className="bg-slate-900/60 rounded-xl p-5 border border-slate-800/80">
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm font-medium text-slate-300 flex items-center gap-1.5">
              <Sparkles className="w-4 h-4 text-purple-400" />
              AI Generation Probability
            </span>
            <span className="text-xl font-extrabold text-purple-400">{aiProbability}%</span>
          </div>
          <div className="w-full bg-slate-800 rounded-full h-3 overflow-hidden">
            <div 
              className="h-full bg-gradient-to-r from-purple-500 via-pink-500 to-rose-500 transition-all duration-1000"
              style={{ width: `${aiProbability}%` }}
            />
          </div>
          <p className="text-xs text-slate-400 mt-2">
            Estimated likelihood of deepfake models (GANs, Diffusion, LLMs, Voice Clones).
          </p>
        </div>
      </div>

      {/* Detailed Executive Summary */}
      {summary && (
        <div className="p-4 rounded-xl bg-slate-900/40 border border-slate-800/60">
          <h4 className="text-xs uppercase tracking-wider font-semibold text-slate-400 mb-1 flex items-center gap-1.5">
            <Info className="w-4 h-4 text-brand-500" />
            Detection Summary
          </h4>
          <p className="text-sm text-slate-300 leading-relaxed">{summary}</p>
        </div>
      )}

      {/* Metrics Breakdown Grid */}
      {metrics && metrics.length > 0 && (
        <div className="space-y-3">
          <h4 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
            <Activity className="w-4 h-4 text-brand-500" />
            Extracted Feature Metrics
          </h4>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            {metrics.map((item, idx) => (
              <div key={idx} className="p-3.5 rounded-xl bg-slate-900/80 border border-slate-800">
                <span className="text-xs text-slate-400 block truncate">{item.name}</span>
                <div className="flex items-baseline justify-between mt-1">
                  <span className="text-lg font-bold text-white">{item.value}</span>
                  <span className={`text-xs font-semibold px-1.5 py-0.5 rounded ${
                    item.status === 'GOOD' ? 'bg-emerald-500/20 text-emerald-400' :
                    item.status === 'WARN' ? 'bg-amber-500/20 text-amber-400' :
                    'bg-rose-500/20 text-rose-400'
                  }`}>
                    {item.status}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Flags & Key Findings List */}
      {flags && flags.length > 0 && (
        <div className="space-y-3 pt-2">
          <h4 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-amber-400" />
            Key Flags & Verification Indicators
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
            {flags.map((flag, i) => (
              <div 
                key={i} 
                className={`flex items-start gap-3 p-3 rounded-xl border text-sm ${
                  flag.type === 'danger' ? 'bg-rose-500/5 border-rose-500/20 text-slate-300' :
                  flag.type === 'warning' ? 'bg-amber-500/5 border-amber-500/20 text-slate-300' :
                  'bg-emerald-500/5 border-emerald-500/20 text-slate-300'
                }`}
              >
                {flag.type === 'danger' && <XCircle className="w-4 h-4 text-rose-400 mt-0.5 shrink-0" />}
                {flag.type === 'warning' && <AlertTriangle className="w-4 h-4 text-amber-400 mt-0.5 shrink-0" />}
                {flag.type === 'success' && <CheckCircle className="w-4 h-4 text-emerald-400 mt-0.5 shrink-0" />}
                <div>
                  <span className="font-semibold text-slate-100 block">{flag.title}</span>
                  <span className="text-xs text-slate-400 leading-snug">{flag.description}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
