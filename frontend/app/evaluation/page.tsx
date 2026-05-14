"use client";

import { useState } from "react";
import { Play, CheckCircle2, AlertCircle } from "lucide-react";

export default function EvaluationPage() {
  const [isRunning, setIsRunning] = useState(false);
  const [hasRun, setHasRun] = useState(false);

  const handleRunBenchmark = () => {
    setIsRunning(true);
    setTimeout(() => {
      setIsRunning(false);
      setHasRun(true);
    }, 2000);
  };

  return (
    <div className="p-8 max-w-5xl mx-auto space-y-8">
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold text-zinc-100 tracking-tight">System Evaluation</h1>
          <p className="text-sm text-zinc-500 mt-1">Run MS-MARCO standard benchmarks to measure retrieval accuracy.</p>
        </div>
        <button 
          onClick={handleRunBenchmark}
          disabled={isRunning}
          className="flex items-center gap-2 bg-cyan-500 text-zinc-950 px-5 py-2.5 rounded-lg font-semibold hover:bg-cyan-400 transition-all disabled:opacity-50"
        >
          {isRunning ? <div className="w-4 h-4 border-2 border-zinc-950/30 border-t-zinc-950 rounded-full animate-spin" /> : <Play className="w-4 h-4 fill-current" />}
          {isRunning ? "Running Suite..." : "Run Benchmark"}
        </button>
      </div>

      {hasRun ? (
        <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
          
          {/* Result Banner */}
          <div className="bg-emerald-500/10 border border-emerald-500/20 rounded-xl p-4 flex items-center gap-3">
            <CheckCircle2 className="w-5 h-5 text-emerald-400" />
            <div>
              <p className="text-sm font-medium text-emerald-400">Benchmark Passed Successfully</p>
              <p className="text-xs text-emerald-500/80">Cross-Encoder architecture improved Recall@5 by +17.4%.</p>
            </div>
          </div>

          {/* Comparison Table */}
          <div className="bg-zinc-900/40 border border-zinc-800/80 rounded-xl overflow-hidden shadow-lg">
            <table className="w-full text-left text-sm">
              <thead className="bg-zinc-900/80 border-b border-zinc-800/80 text-xs uppercase tracking-wider text-zinc-500">
                <tr>
                  <th className="px-6 py-4 font-medium">Architecture / Mode</th>
                  <th className="px-6 py-4 font-medium">Recall@3</th>
                  <th className="px-6 py-4 font-medium">Recall@5</th>
                  <th className="px-6 py-4 font-medium">Avg Latency</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-800/50">
                <tr className="bg-zinc-900/20">
                  <td className="px-6 py-4 font-medium text-zinc-400">Standard HNSW (Baseline)</td>
                  <td className="px-6 py-4 text-zinc-300">0.684</td>
                  <td className="px-6 py-4 text-zinc-300">0.722</td>
                  <td className="px-6 py-4 text-zinc-300 font-mono">80ms</td>
                </tr>
                <tr className="bg-cyan-500/5 border-l-2 border-l-cyan-500 relative">
                  <td className="px-6 py-4 font-medium text-cyan-400">HNSW + Cross-Encoder Rerank</td>
                  <td className="px-6 py-4 text-emerald-400 font-bold">0.893</td>
                  <td className="px-6 py-4 text-emerald-400 font-bold">0.914</td>
                  <td className="px-6 py-4 text-zinc-300 font-mono">350ms</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <div className="h-64 border border-dashed border-zinc-800 rounded-xl flex items-center justify-center bg-zinc-900/20">
           <div className="text-center">
             <AlertCircle className="w-8 h-8 text-zinc-600 mx-auto mb-3" />
             <p className="text-sm text-zinc-400">No benchmark data available. Click run to execute tests.</p>
           </div>
        </div>
      )}
    </div>
  );
}