"use client";

import { useState, useRef } from "react";
import { motion } from "framer-motion";
import { UploadCloud, FileText, Trash2, Database, CheckCircle2, Cpu, Zap, FileCode2, AlertCircle } from "lucide-react";
import { useAppStore } from "@/lib/store";

const pipelineSteps = [
  { id: 1, name: "Extracting Text", icon: FileText },
  { id: 2, name: "Recursive Chunking", icon: FileCode2 },
  { id: 3, name: "Google Embeddings", icon: Cpu },
  { id: 4, name: "HNSW Indexing", icon: Database },
];

export default function KnowledgeBasePage() {
  const { datasetVersion, setDatasetVersion } = useAppStore();
  const [isUploading, setIsUploading] = useState(false);
  const [activeStep, setActiveStep] = useState(0);
  const [error, setError] = useState<string | null>(null);
  
  // Ref for the hidden file input
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [docs, setDocs] = useState([
    { name: "dsa_notes_v1.pdf", chunks: 142, size: "2.4 MB", date: "System Init" }
  ]);

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    
    if (!file.name.endsWith(".pdf")) {
      setError("Only PDF files are supported by the engine.");
      return;
    }

    setError(null);
    setIsUploading(true);
    setActiveStep(1); // Start UI Pipeline

    // Create the payload for FastAPI
    const formData = new FormData();
    formData.append("file", file);

    // UX Trick: We progress the UI pipeline while waiting for the backend to respond
    const timer2 = setTimeout(() => setActiveStep(2), 1200);
    const timer3 = setTimeout(() => setActiveStep(3), 2500);

    try {
      // 🔌 HIT THE REAL BACKEND
      const res = await fetch("http://localhost:8000/api/upload", {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const errData = await res.json();
        throw new Error(errData.detail || "Upload failed");
      }

      const data = await res.json();

      // Backend succeeded! Fast-forward pipeline to the end
      clearTimeout(timer2);
      clearTimeout(timer3);
      setActiveStep(4); 

      setTimeout(() => {
        setIsUploading(false);
        setActiveStep(0);
        
        // Update global version using the REAL version from Redis/FastAPI
        if (data.version) setDatasetVersion(data.version);
        
        // Add the real file to our UI table
        setDocs([{ 
          name: file.name, 
          chunks: data.chunks_inserted || "Unknown", 
          size: (file.size / (1024 * 1024)).toFixed(2) + " MB", 
          date: "Just now" 
        }, ...docs]);
      }, 1500);

    } catch (err: any) {
      console.error(err);
      setError(err.message === "Failed to fetch" 
        ? "FastAPI server is offline. Please start it on port 8000." 
        : err.message);
      setIsUploading(false);
      setActiveStep(0);
    }
    
    // Reset input so you can upload the same file again if needed
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  return (
    <div className="p-6 md:p-8 w-full max-w-7xl mx-auto space-y-6">
      {/* Removed the redundant title since it's in the top bar */}
      
      {error && (
        <div className="bg-red-500/10 border border-red-500/20 text-red-400 p-4 rounded-xl flex items-center gap-3 text-sm">
          <AlertCircle className="w-5 h-5 flex-shrink-0" />
          <p>{error}</p>
        </div>
      )}

      {/* Adjusted grid to give the table much more room (lg:col-span-3) */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        
        {/* Left Col: Upload & Pipeline */}
        <div className="lg:col-span-2 space-y-6">
          
          {/* Hidden File Input */}
          <input 
            type="file" 
            accept="application/pdf" 
            ref={fileInputRef} 
            onChange={handleFileChange} 
            className="hidden" 
          />

          {/* Dropzone */}
          <div 
            onClick={() => !isUploading && fileInputRef.current?.click()}
            className={`border-2 border-dashed rounded-xl p-8 flex flex-col items-center justify-center min-h-[200px] text-center transition-all duration-300 ${
              isUploading 
                ? "border-cyan-500/50 bg-cyan-500/5 cursor-not-allowed" 
                : "border-zinc-800 bg-zinc-900/30 hover:border-cyan-500/30 hover:bg-zinc-800/50 cursor-pointer shadow-sm hover:shadow-[0_0_15px_rgba(6,182,212,0.1)]"
            }`}
          >
            <UploadCloud className={`w-10 h-10 mb-4 ${isUploading ? "text-cyan-500 animate-bounce" : "text-zinc-500"}`} />
            <h3 className="text-sm font-semibold text-zinc-200">
              {isUploading ? "Processing Document..." : "Select PDF Document"}
            </h3>
            <p className="text-xs text-zinc-500 mt-2">Maximum file size: 10MB</p>
          </div>

          {/* Pipeline Visualizer */}
          {isUploading && (
            <div className="bg-zinc-900/50 border border-zinc-800/80 rounded-xl p-5 shadow-lg">
              <h4 className="text-xs font-medium text-zinc-400 uppercase tracking-wider mb-5 flex items-center gap-2">
                <Zap className="w-3.5 h-3.5 text-cyan-500" /> Active Pipeline
              </h4>
              <div className="space-y-5 relative before:absolute before:inset-0 before:ml-[11px] before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-0.5 before:bg-gradient-to-b before:from-transparent before:via-zinc-800 before:to-transparent">
                {pipelineSteps.map((step) => {
                  const isActive = activeStep === step.id;
                  const isDone = activeStep > step.id;
                  return (
                    <div key={step.id} className="relative flex items-center gap-4 z-10">
                      <div className={`w-6 h-6 rounded-full flex items-center justify-center border-2 bg-zinc-950 transition-colors ${
                        isActive ? "border-cyan-500 shadow-[0_0_10px_rgba(6,182,212,0.5)]" : isDone ? "border-emerald-500" : "border-zinc-800"
                      }`}>
                        {isDone ? <CheckCircle2 className="w-3 h-3 text-emerald-500" /> : <step.icon className={`w-3 h-3 ${isActive ? "text-cyan-500" : "text-zinc-600"}`} />}
                      </div>
                      <span className={`text-sm ${isActive ? "text-zinc-100 font-medium" : isDone ? "text-zinc-400" : "text-zinc-600"}`}>
                        {step.name}
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>

        {/* Right Col: Document Registry Table (Now much wider) */}
        <div className="lg:col-span-3">
          <div className="bg-zinc-900/40 border border-zinc-800/80 rounded-xl overflow-x-auto shadow-lg">
            <table className="w-full text-left text-sm whitespace-nowrap">
              <thead className="bg-zinc-900/80 border-b border-zinc-800/80 uppercase tracking-wider text-xs text-zinc-500">
                <tr>
                  <th className="px-6 py-4 font-medium">Filename</th>
                  <th className="px-6 py-4 font-medium">Indexed Chunks</th>
                  <th className="px-6 py-4 font-medium">Size</th>
                  <th className="px-6 py-4 font-medium text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-800/50">
                {docs.map((doc, idx) => (
                  <motion.tr initial={{ opacity: 0 }} animate={{ opacity: 1 }} key={idx} className="hover:bg-zinc-800/20 transition-colors">
                    <td className="px-6 py-4 flex items-center gap-3 text-zinc-200">
                      <FileText className="w-4 h-4 text-zinc-500" /> 
                      <span className="truncate max-w-[200px] block">{doc.name}</span>
                    </td>
                    <td className="px-6 py-4 text-zinc-400 font-mono">
                      {doc.chunks} <span className="text-[10px] text-emerald-500/70 ml-1">✓</span>
                    </td>
                    <td className="px-6 py-4 text-zinc-500">{doc.size}</td>
                    <td className="px-6 py-4 text-right">
                      <button className="text-zinc-500 hover:text-red-400 transition-colors" title="Delete Index">
                        <Trash2 className="w-4 h-4 ml-auto" />
                      </button>
                    </td>
                  </motion.tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        
      </div>
    </div>
  );
}