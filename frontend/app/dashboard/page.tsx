"use client";
import { useAuth } from "../../hooks/useAuth";
import { AuthGuard } from "../../components/AuthGuard";
import Ballpit from "../../components/Ballpit";
import { ChatInterface } from "../../components/dashboard/ChatInterface";
import Link from "next/link";
import { Database, FileText, Globe, Plus } from "lucide-react";

export default function Dashboard() {
  const { session } = useAuth();
  
  return (
    <AuthGuard>
      <div className="min-h-screen relative overflow-hidden bg-background">
        {/* Background Animation */}
        <div className="absolute inset-0 z-0 opacity-50">
          <Ballpit
            count={30}
            gravity={0.1}
            friction={0.995}
            wallBounce={0.9}
            followCursor={false}
          />
        </div>

        <div className="relative z-10 p-4 md:p-6 w-full h-screen flex flex-col">
          {/* Header */}
          <header className="mb-6 flex flex-col md:flex-row md:items-center justify-between gap-4 shrink-0">
            <div>
              <Link href="/profile" className="group/profile">
                  <h1 className="text-3xl font-bold bg-linear-to-r from-primary to-primary/60 bg-clip-text text-transparent group-hover/profile:opacity-80 transition-opacity cursor-pointer">
                    Hello, {session?.user?.name || "Explorer"}
                  </h1>
              </Link>
              <p className="text-muted-foreground mt-1">Ask OmniQ anything about your sources.</p>
            </div>
             <Link href="/dashboard/sources">
                <button className="group relative px-6 py-2.5 rounded-xl bg-primary/10 hover:bg-primary/20 text-primary font-medium transition-all duration-300 border border-primary/20 hover:border-primary/40 flex items-center gap-2 overflow-hidden">
                  <span className="relative z-10 flex items-center gap-2">
                    <Plus className="w-4 h-4" />
                    Manage Sources
                  </span>
                  <div className="absolute inset-0 bg-primary/10 translate-y-[101%] group-hover:translate-y-0 transition-transform duration-300" />
                </button>
             </Link>
          </header>

          {/* Main Content - Centered Chat */}
          <div className="flex-1 flex flex-col w-full mb-4 min-h-0 overflow-hidden">
            <div className="flex-1 h-full min-h-0">
               <ChatInterface />
            </div>
             
             {/* Quick Status / Hint */}
             <div className="mt-4 flex items-center justify-center gap-6 text-sm text-muted-foreground opacity-70">
                <div className="flex items-center gap-1.5">
                   <Globe className="w-3.5 h-3.5" />
                   <span>Websites supported</span>
                </div>
                <div className="flex items-center gap-1.5">
                   <FileText className="w-3.5 h-3.5" />
                   <span>PDF analysis</span>
                </div>
                <div className="flex items-center gap-1.5">
                   <Database className="w-3.5 h-3.5" />
                   <span>Database connection</span>
                </div>
             </div>
          </div>
        </div>
      </div>
    </AuthGuard>
  );
}
