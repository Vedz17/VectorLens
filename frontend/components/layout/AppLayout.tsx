"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Activity, Database, LayoutDashboard, TerminalSquare, Settings2, Zap } from "lucide-react";
import { useAppStore } from "@/lib/store";

const navItems = [
  { name: "Dashboard", href: "/dashboard", icon: LayoutDashboard },
  { name: "Knowledge Base", href: "/knowledge-base", icon: Database },
  { name: "Playground", href: "/", icon: TerminalSquare }, // Setting Playground as default '/'
  { name: "Evaluation", href: "/evaluation", icon: Activity },
];

export function AppLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const datasetVersion = useAppStore((state) => state.datasetVersion);

  return (
    <div className="flex h-screen w-full bg-zinc-950 text-zinc-50 overflow-hidden selection:bg-cyan-500/30 font-sans">
      
      {/* SIDEBAR */}
      <aside className="w-64 border-r border-zinc-800/50 bg-zinc-900/20 flex flex-col backdrop-blur-xl">
        <div className="h-16 flex items-center px-6 border-b border-zinc-800/50">
          <div className="flex items-center gap-2 text-zinc-100 font-semibold tracking-tight">
            <div className="w-6 h-6 rounded bg-cyan-500 flex items-center justify-center shadow-[0_0_15px_rgba(6,182,212,0.4)]">
              <Database className="w-3.5 h-3.5 text-zinc-950" />
            </div>
            VectorLens <span className="text-zinc-500 font-normal text-xs ml-1 bg-zinc-800/50 px-1.5 py-0.5 rounded">Engine</span>
          </div>
        </div>
        
        <nav className="flex-1 px-3 py-6 space-y-1">
          {navItems.map((item) => {
            const isActive = pathname === item.href || (pathname === '/' && item.href === '/');
            return (
              <Link key={item.name} href={item.href}>
                <span className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 ${
                  isActive 
                    ? "bg-cyan-500/10 text-cyan-400 border border-cyan-500/20" 
                    : "text-zinc-400 hover:bg-zinc-800/50 hover:text-zinc-100 border border-transparent"
                }`}>
                  <item.icon className={`w-4 h-4 ${isActive ? "text-cyan-400" : "text-zinc-500"}`} />
                  {item.name}
                </span>
              </Link>
            );
          })}
        </nav>
        
        <div className="p-4 border-t border-zinc-800/50">
          <div className="flex items-center gap-2 text-xs text-zinc-500">
            <Settings2 className="w-3.5 h-3.5" /> Core v1.0
          </div>
        </div>
      </aside>

      {/* MAIN CONTENT AREA */}
      <div className="flex-1 flex flex-col h-full overflow-hidden relative">
        
        {/* TOP STATUS BAR */}
        <header className="h-16 flex items-center justify-between px-8 border-b border-zinc-800/50 bg-zinc-950/80 backdrop-blur-md z-10">
          <div className="text-sm font-medium text-zinc-300 flex items-center gap-2 capitalize">
             {pathname === '/' ? 'Playground' : pathname.replace('/', '').replace('-', ' ')}
          </div>
          
          {/* Real-time System Indicators */}
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-medium shadow-[0_0_10px_rgba(16,185,129,0.05)]">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
              HNSW Active
            </div>
            <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-cyan-500/10 border border-cyan-500/20 text-cyan-400 text-xs font-medium">
              <Zap className="w-3 h-3 fill-current" />
              Redis Ready
            </div>
            <div className="h-4 w-px bg-zinc-800 mx-1" />
            <span className="text-xs font-mono text-zinc-500 tracking-wider">v{datasetVersion}</span>
          </div>
        </header>

        {/* PAGE INJECTION */}
        <main className="flex-1 overflow-auto bg-zinc-950">
          {children}
        </main>
      </div>
    </div>
  );
}