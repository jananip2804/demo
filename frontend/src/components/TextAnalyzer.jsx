import React, { useState } from 'react';
import { 
  FileText, 
  Upload, 
  Sparkles, 
  CheckCircle, 
  AlertCircle, 
  RefreshCw, 
  ArrowRight,
  ShieldCheck,
  FileCheck,
  Zap
} from 'lucide-react';
import AnalysisResultCard from './AnalysisResultCard';

const SAMPLE_FAKE_NEWS = `BREAKING: Secret Government Agency Admits Weather Is Controlled by Satellite Lasers!
In an unverified audio leak from a high-level briefing, officials allegedly confirmed that recent hurricanes were artificially created using concentrated orbital frequency emitters. Scientists around the globe have been ordered to remain silent under penalty of non-disclosure agreements. Share before this article gets taken down!`;

const SAMPLE_REAL_NEWS = `Global Climate Summit Concludes with Agreement on Renewable Energy Investments
Delegates from over 190 nations gathered in Geneva this week to sign a landmark multilateral accord aiming to accelerate transition towards solar and wind infrastructure. Independent scientific panels presented verified meteorological data supporting the target goals set for 2030.`;

export default function TextAnalyzer() {
  const [textInput, setTextInput] = useState('');
  const [selectedFile, setSelectedFile] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState(null);

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
      // Read file content if text
      if (file.type === 'text/plain') {
        const reader = new FileReader();
        reader.onload = (event) => setTextInput(event.target.result);
        reader.readAsText(file);
      } else {
        setTextInput(`[Uploaded Document: ${file.name} - Ready for NLP verification]`);
      }
    }
  };

  const handleAnalyze = () => {
    if (!textInput.trim() && !selectedFile) return;

    setIsAnalyzing(true);
    setResult(null);

    // Simulate AI model inference
    setTimeout(() => {
      const isFake = textInput.toLowerCase().includes('secret government') || 
                     textInput.toLowerCase().includes('laser') || 
                     textInput.toLowerCase().includes('taken down') ||
                     textInput.toLowerCase().includes('unverified');

      if (isFake) {
        setResult({
          verdict: 'FAKE',
          confidence: 94,
          aiProbability: 88,
          summary: 'High probability of fabricated sensationalist content. NLP models detected excessive emotional manipulation tokens, clickbait structural patterns, and unverified conspiracy claim tropes.',
          metrics: [
            { name: 'LLM Generation Risk', value: '88%', status: 'BAD' },
            { name: 'Source Reputation', value: 'Low / Unknown', status: 'BAD' },
            { name: 'Sensationalism Index', value: '9.2 / 10', status: 'BAD' },
            { name: 'Factual Cross-Check', value: '0 / 5 Match', status: 'BAD' },
          ],
          flags: [
            { type: 'danger', title: 'Unsubstantiated Claim Alert', description: 'Mentions orbital lasers & weather control without citations to peer-reviewed datasets.' },
            { type: 'danger', title: 'Viral Urgency Trigger', description: '"Share before this article gets taken down" is a classic social engineering prompt.' },
            { type: 'warning', title: 'Synthetic Syntax Pattern', description: 'Stylistic markers align closely with fine-tuned text-generation prompts.' },
            { type: 'success', title: 'Grammar Integrity', description: 'High syntactic coherence (typical of automated AI generators).' }
          ]
        });
      } else {
        setResult({
          verdict: 'AUTHENTIC',
          confidence: 96,
          aiProbability: 6,
          summary: 'Article content exhibits high factual alignment with reputable global news wire archives. Syntactic distribution aligns with human journalism standards.',
          metrics: [
            { name: 'Factual Accuracy Score', value: '96%', status: 'GOOD' },
            { name: 'Publisher Authority', value: 'Verified Tier-1', status: 'GOOD' },
            { name: 'Objectivity Score', value: '8.8 / 10', status: 'GOOD' },
            { name: 'Cross-Source Matches', value: '14 Outlets', status: 'GOOD' },
          ],
          flags: [
            { type: 'success', title: 'Cross-Referenced Sources', description: 'Claims matched with Geneva press releases & verified international news wires.' },
            { type: 'success', title: 'Neutral Emotional Tone', description: 'Low emotional polarization and zero clickbait trigger keywords detected.' },
            { type: 'success', title: 'Human Writing Variance', description: 'Sentence perplexity & burstiness profile matches human investigative reporting.' }
          ]
        });
      }

      setIsAnalyzing(false);
    }, 1800);
  };

  return (
    <div className="space-y-8">
      {/* Input Section */}
      <div className="glass-panel rounded-2xl p-6 md:p-8 space-y-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 text-brand-500 font-semibold text-sm">
              <FileText className="w-4 h-4" />
              <span>NLP & Fact-Checking Engine</span>
            </div>
            <h2 className="text-xl md:text-2xl font-bold text-white mt-1">Text & Article Analysis</h2>
            <p className="text-sm text-slate-400">
              Paste an article body, headline, or upload documents to detect AI-generated text and fake news claims.
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => { setTextInput(SAMPLE_REAL_NEWS); setSelectedFile(null); }}
              className="text-xs px-3 py-1.5 rounded-lg bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 transition"
            >
              + Load Real Sample
            </button>
            <button
              onClick={() => { setTextInput(SAMPLE_FAKE_NEWS); setSelectedFile(null); }}
              className="text-xs px-3 py-1.5 rounded-lg bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/30 transition"
            >
              + Load Fake Sample
            </button>
          </div>
        </div>

        {/* Text Area */}
        <div className="space-y-2">
          <label className="text-xs font-semibold uppercase tracking-wider text-slate-300 flex justify-between">
            <span>Article Content / Text Input</span>
            <span>{textInput.length} Characters</span>
          </label>
          <textarea
            value={textInput}
            onChange={(e) => setTextInput(e.target.value)}
            placeholder="Paste news headline, article paragraph, or claim text here..."
            rows={6}
            className="w-full glass-input rounded-xl p-4 text-sm font-sans placeholder-slate-500 focus:outline-none transition resize-none"
          />
        </div>

        {/* File Upload Dropzone */}
        <div className="border-2 border-dashed border-slate-700/80 hover:border-brand-500/60 rounded-xl p-6 text-center transition bg-slate-900/40 relative group">
          <input
            type="file"
            accept=".txt,.pdf,.docx"
            onChange={handleFileUpload}
            className="absolute inset-0 opacity-0 cursor-pointer w-full h-full"
          />
          <div className="flex flex-col items-center gap-2">
            <div className="p-3 rounded-full bg-slate-800 text-brand-500 group-hover:bg-brand-500 group-hover:text-slate-950 transition">
              <Upload className="w-5 h-5" />
            </div>
            <div className="text-sm font-medium text-slate-300">
              {selectedFile ? (
                <span className="text-brand-400 font-semibold flex items-center gap-1.5">
                  <FileCheck className="w-4 h-4" />
                  Selected File: {selectedFile.name}
                </span>
              ) : (
                <span>
                  Drop document file here, or <span className="text-brand-400 underline">browse</span>
                </span>
              )}
            </div>
            <p className="text-xs text-slate-500">Supports .TXT, .PDF, .DOCX up to 25MB</p>
          </div>
        </div>

        {/* Action Button */}
        <div className="flex justify-end pt-2">
          <button
            onClick={handleAnalyze}
            disabled={(!textInput.trim() && !selectedFile) || isAnalyzing}
            className={`flex items-center gap-2.5 px-7 py-3.5 rounded-xl font-semibold text-white shadow-lg transition ${
              (!textInput.trim() && !selectedFile) || isAnalyzing
                ? 'bg-slate-800 text-slate-500 cursor-not-allowed border border-slate-700'
                : 'bg-gradient-to-r from-brand-600 via-brand-500 to-purple-600 hover:from-brand-500 hover:to-purple-500 shadow-brand-500/25 hover:shadow-brand-500/40 transform hover:-translate-y-0.5'
            }`}
          >
            {isAnalyzing ? (
              <>
                <RefreshCw className="w-5 h-5 animate-spin text-cyan-300" />
                <span>Running Transformer NLP Models...</span>
              </>
            ) : (
              <>
                <Zap className="w-5 h-5 text-cyan-300 fill-cyan-300/30" />
                <span>Analyze Text Authenticity</span>
                <ArrowRight className="w-4 h-4 ml-1" />
              </>
            )}
          </button>
        </div>
      </div>

      {/* Result Section */}
      {result && (
        <AnalysisResultCard 
          result={result} 
          onReset={() => { setResult(null); setTextInput(''); setSelectedFile(null); }}
          type="Text"
        />
      )}
    </div>
  );
}
