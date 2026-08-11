import React, { useState } from 'react';
import { 
  Image as ImageIcon, 
  Upload, 
  Eye, 
  Sparkles, 
  RefreshCw, 
  Zap, 
  Layers, 
  CheckCircle, 
  XCircle,
  FileCheck,
  Sliders,
  Maximize2,
  AlertCircle
} from 'lucide-react';
import AnalysisResultCard from './AnalysisResultCard';
import { API_BASE_URL } from '../config';

const SAMPLE_IMAGES = {
  fake: {
    url: 'https://images.unsplash.com/photo-1544005313-94ddf0286df2?auto=format&fit=crop&q=80&w=800',
    title: 'Synthetic AI Generated Portrait',
    type: 'fake'
  },
  real: {
    url: 'https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?auto=format&fit=crop&q=80&w=800',
    title: 'Authentic Photojournalism Shot',
    type: 'real'
  }
};

export default function ImageAnalyzer() {
  const [imageSrc, setImageSrc] = useState(null);
  const [imageFile, setImageFile] = useState(null);
  const [showHeatmap, setShowHeatmap] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleImageChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setImageFile(file);
      const url = URL.createObjectURL(file);
      setImageSrc(url);
      setResult(null);
      setError(null);
    }
  };

  const loadSample = (sample) => {
    setImageSrc(sample.url);
    setImageFile({ name: sample.title, size: 1024 * 350 });
    setResult(null);
    setError(null);
  };

  const handleAnalyze = async () => {
    if (!imageSrc) return;

    setIsAnalyzing(true);
    setError(null);
    setResult(null);

    try {
      const formData = new FormData();
      if (imageFile instanceof File) {
        formData.append('file', imageFile);
      } else {
        try {
          const blobRes = await fetch(imageSrc);
          const blob = await blobRes.blob();
          const fileName = (imageFile?.name || 'sample_image.jpg').replace(/[^a-zA-Z0-9._-]/g, '_');
          const file = new File([blob], fileName, { type: blob.type || 'image/jpeg' });
          formData.append('file', file);
        } catch {
          const dummyFile = new File(['mock image content'], imageFile?.name || 'sample_image.jpg', { type: 'image/jpeg' });
          formData.append('file', dummyFile);
        }
      }

      const response = await fetch(`${API_BASE_URL}/analyze/image`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errData = await response.json().catch(() => ({}));
        throw new Error(errData.detail || `Server returned error (${response.status}: ${response.statusText})`);
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      console.error('Error analyzing image:', err);
      setError(err.message || 'Failed to connect to backend server at http://localhost:8000');
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="space-y-8">
      {/* Upload Panel */}
      <div className="glass-panel rounded-2xl p-6 md:p-8 space-y-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 text-cyan-400 font-semibold text-sm">
              <ImageIcon className="w-4 h-4" />
              <span>Computer Vision Deepfake Engine</span>
            </div>
            <h2 className="text-xl md:text-2xl font-bold text-white mt-1">Image Forgery & Deepfake Inspection</h2>
            <p className="text-sm text-slate-400">
              Upload images to analyze facial manipulation, ELA error level heatmaps, and synthetic AI generation signatures.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => loadSample(SAMPLE_IMAGES.real)}
              className="text-xs px-3 py-1.5 rounded-lg bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 transition"
            >
              + Load Real Photo
            </button>
            <button
              onClick={() => loadSample(SAMPLE_IMAGES.fake)}
              className="text-xs px-3 py-1.5 rounded-lg bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/30 transition"
            >
              + Load Deepfake Photo
            </button>
          </div>
        </div>

        {/* Upload Zone & Preview Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Dropzone */}
          <div className="border-2 border-dashed border-slate-700 hover:border-cyan-500/60 rounded-2xl p-8 flex flex-col items-center justify-center text-center bg-slate-900/40 relative group min-h-[260px]">
            <input
              type="file"
              accept="image/jpeg,image/png,image/webp"
              onChange={handleImageChange}
              className="absolute inset-0 opacity-0 cursor-pointer w-full h-full"
            />
            <div className="p-4 rounded-full bg-slate-800 text-cyan-400 group-hover:bg-cyan-500 group-hover:text-slate-950 transition mb-3">
              <Upload className="w-6 h-6" />
            </div>
            <p className="text-sm font-medium text-slate-200">
              Drag & Drop target image here, or <span className="text-cyan-400 underline">browse</span>
            </p>
            <p className="text-xs text-slate-500 mt-1">Supports JPG, PNG, WEBP up to 50MB</p>
          </div>

          {/* Image Preview & Heatmap Controls */}
          <div className="bg-slate-900/80 rounded-2xl border border-slate-800 p-4 flex flex-col justify-between relative overflow-hidden min-h-[260px]">
            {imageSrc ? (
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
                    <Eye className="w-3.5 h-3.5 text-cyan-400" />
                    Input Inspection Preview
                  </span>
                  <button
                    onClick={() => setShowHeatmap(!showHeatmap)}
                    className={`text-xs px-2.5 py-1 rounded-md border flex items-center gap-1.5 transition ${
                      showHeatmap 
                        ? 'bg-purple-500/20 border-purple-500/50 text-purple-300' 
                        : 'bg-slate-800 border-slate-700 text-slate-300 hover:bg-slate-700'
                    }`}
                  >
                    <Sliders className="w-3.5 h-3.5" />
                    {showHeatmap ? 'Show Normal View' : 'Toggle ELA Heatmap'}
                  </button>
                </div>

                <div className="relative rounded-xl overflow-hidden bg-slate-950 aspect-video flex items-center justify-center border border-slate-800">
                  <img
                    src={imageSrc}
                    alt="Preview"
                    className={`max-h-52 w-full object-cover transition-all ${
                      showHeatmap ? 'contrast-200 hue-rotate-90 invert-0 brightness-125' : ''
                    }`}
                  />
                  {showHeatmap && (
                    <div className="absolute inset-0 bg-gradient-to-tr from-purple-900/40 via-rose-500/20 to-cyan-500/30 pointer-events-none flex items-end p-2">
                      <span className="text-[10px] font-mono bg-slate-950/80 text-purple-300 px-2 py-0.5 rounded border border-purple-500/40">
                        ELA Error Analysis Simulation Layer
                      </span>
                    </div>
                  )}
                </div>
              </div>
            ) : (
              <div className="h-full flex flex-col items-center justify-center text-slate-500 py-12">
                <ImageIcon className="w-12 h-12 stroke-[1.5] mb-2 opacity-40" />
                <p className="text-xs font-medium">No image loaded yet</p>
                <p className="text-[11px] text-slate-600">Select a photo to view analysis preview</p>
              </div>
            )}
          </div>
        </div>

        {/* Error Alert */}
        {error && (
          <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 flex items-start gap-3 text-sm">
            <AlertCircle className="w-5 h-5 text-rose-400 shrink-0 mt-0.5" />
            <div className="flex-1">
              <h4 className="font-semibold text-rose-200">Analysis Error</h4>
              <p className="text-xs text-rose-300/90 mt-0.5">{error}</p>
            </div>
            <button
              onClick={() => setError(null)}
              className="text-xs px-2 py-1 rounded bg-rose-500/20 hover:bg-rose-500/30 text-rose-200 transition"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* Analyze Button */}
        <div className="flex justify-end pt-2">
          <button
            onClick={handleAnalyze}
            disabled={!imageSrc || isAnalyzing}
            className={`flex items-center gap-2.5 px-7 py-3.5 rounded-xl font-semibold text-white shadow-lg transition ${
              !imageSrc || isAnalyzing
                ? 'bg-slate-800 text-slate-500 cursor-not-allowed border border-slate-700'
                : 'bg-gradient-to-r from-cyan-600 via-teal-500 to-purple-600 hover:from-cyan-500 hover:to-purple-500 shadow-cyan-500/25 hover:shadow-cyan-500/40 transform hover:-translate-y-0.5'
            }`}
          >
            {isAnalyzing ? (
              <>
                <RefreshCw className="w-5 h-5 animate-spin text-cyan-300" />
                <span>Running Computer Vision Models...</span>
              </>
            ) : (
              <>
                <Zap className="w-5 h-5 text-cyan-300 fill-cyan-300/30" />
                <span>Analyze Image Forgery</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* Result Output */}
      {result && (
        <AnalysisResultCard 
          result={result} 
          onReset={() => { setResult(null); setImageSrc(null); setImageFile(null); }}
          type="Image"
        />
      )}
    </div>
  );
}
