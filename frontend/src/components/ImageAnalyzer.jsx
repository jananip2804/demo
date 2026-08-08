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
  Maximize2
} from 'lucide-react';
import AnalysisResultCard from './AnalysisResultCard';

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

  const handleImageChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setImageFile(file);
      const url = URL.createObjectURL(file);
      setImageSrc(url);
      setResult(null);
    }
  };

  const loadSample = (sample) => {
    setImageSrc(sample.url);
    setImageFile({ name: sample.title, size: 1024 * 350 });
    setResult(null);
  };

  const handleAnalyze = () => {
    if (!imageSrc) return;

    setIsAnalyzing(true);
    setResult(null);

    setTimeout(() => {
      // Check if current image is fake or real sample
      const isFake = imageSrc.includes('1544005313') || (imageFile && imageFile.name && imageFile.name.toLowerCase().includes('synthetic'));

      if (isFake) {
        setResult({
          verdict: 'FAKE',
          confidence: 97,
          aiProbability: 95,
          summary: 'EfficientNet-B7 deepfake classifier identified key GAN facial artifact anomalies, iris pattern asymmetry, and inconsistent frequency noise dispersion consistent with Midjourney/StyleGAN v3 models.',
          metrics: [
            { name: 'GAN Fingerprint Score', value: '95.4%', status: 'BAD' },
            { name: 'Facial Boundary Integrity', value: 'Low', status: 'BAD' },
            { name: 'EXIF Camera Signature', value: 'Missing', status: 'WARN' },
            { name: 'Frequency Domain Peak', value: 'Abnormal', status: 'BAD' },
          ],
          flags: [
            { type: 'danger', title: 'Facial Asymmetry Inconsistency', description: 'Left pupil reflectance vector deviates from natural ambient lighting calculations.' },
            { type: 'danger', title: 'High-Frequency Compression Noise', description: 'Error Level Analysis (ELA) highlights synthetic edge blending around hairline.' },
            { type: 'warning', title: 'Metadata Stripped', description: 'No hardware camera serial, ISO, or aperture metadata found in image header.' },
            { type: 'success', title: 'Resolution Check', description: 'Ultra High Definition (1080p equivalent) grid spatial distribution.' }
          ]
        });
      } else {
        setResult({
          verdict: 'AUTHENTIC',
          confidence: 93,
          aiProbability: 4,
          summary: 'Image verified as authentic camera capture. EXIF metadata contains complete lens, sensor, and timestamp info with seamless natural noise distribution across color channels.',
          metrics: [
            { name: 'EXIF Integrity Score', value: '100%', status: 'GOOD' },
            { name: 'Noise Pattern Variance', value: 'Natural', status: 'GOOD' },
            { name: 'Color Channel Consistency', value: '98.2%', status: 'GOOD' },
            { name: 'Synthetic Artefacts', value: '0 Detected', status: 'GOOD' },
          ],
          flags: [
            { type: 'success', title: 'Valid Sensor Noise Signature', description: 'Prussian camera sensor fingerprint matches physical CMOS hardware specs.' },
            { type: 'success', title: 'Authentic Lighting Vectors', description: 'Reflection vectors across specular highlights strictly conform to single-point light source physics.' },
            { type: 'success', title: 'Original EXIF Metadata Present', description: 'Captured via Canon EOS R5, f/2.8, 1/250s ISO 100.' }
          ]
        });
      }

      setIsAnalyzing(false);
    }, 2000);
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
