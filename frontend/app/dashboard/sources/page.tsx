
"use client";
import { useAuth } from "../../../hooks/useAuth";
import { AuthGuard } from "../../../components/AuthGuard";
import Ballpit from "../../../components/Ballpit";
import { useState } from "react";
import { SourceSelector } from "../../../components/dashboard/SourceSelector";
import { SourceUploader } from "../../../components/dashboard/SourceUploader";
import { SourceList } from "../../../components/dashboard/SourceList";
import { ArrowLeft, Sparkles } from "lucide-react";
import Link from "next/link";

type SourceType = 'website' | 'pdf' | 'database';

export default function SourcesPage() {
  const { session } = useAuth();
  const [activeSourceType, setActiveSourceType] = useState<SourceType>('website');
  
  // Dummy state for sources - in a real app this would likely come from context or a query
  const [sources, setSources] = useState([
    { id: '1', type: 'website' as const, name: 'Company Wiki', status: 'active' as const, date: '2 mins ago' },
    { id: '2', type: 'pdf' as const, name: 'Project_Specs_v2.pdf', status: 'active' as const, date: '1 hour ago' },
  ]);

  const handleUpload = (data: any) => {
    // Mimic adding a source
    const newSource = {
      id: Date.now().toString(),
      type: data.type,
      name: data.content || data.file.name,
      status: 'active' as const,
      date: 'Just now',
    };
    setSources([newSource, ...sources]);
  };

  const handleDelete = (id: string) => {
    setSources(sources.filter(s => s.id !== id));
  };

  return (
    <AuthGuard>
      <div className="min-h-screen relative overflow-hidden bg-background">
        {/* Background Animation */}
        <div className="absolute inset-0 z-0 opacity-40 mix-blend-soft-light pointer-events-none">
          <Ballpit
            count={30}
            gravity={0.05}
            friction={0.995}
            wallBounce={0.95}
            followCursor={false}
          />
        </div>

        <div className="relative z-10 flex flex-col h-screen overflow-hidden">
          {/* Main Content Area - Split View */}
          <div className="flex-1 overflow-y-auto lg:overflow-hidden p-4 md:p-6 lg:p-8">
            <div className="max-w-[1600px] mx-auto h-full flex flex-col gap-6">

               {/* Header Section - Matches Dashboard Theme */}
               <header className="flex flex-col gap-2 shrink-0">
                  <Link href="/dashboard" className="group inline-flex items-center text-sm font-medium text-muted-foreground hover:text-primary mb-2 transition-colors w-fit px-3 py-1.5 -ml-3 rounded-lg hover:bg-primary/5">
                    <ArrowLeft className="w-4 h-4 mr-1.5 group-hover:-translate-x-1 transition-transform" />
                    Back to Dashboard
                  </Link>
                  <div>
                    <h1 className="text-3xl md:text-4xl font-bold bg-linear-to-r from-primary to-primary/60 bg-clip-text text-transparent flex items-center gap-3">
                      Manage Sources
                      <span className="hidden md:inline-flex p-1.5 rounded-lg bg-primary/10">
                        <Sparkles className="w-5 h-5 text-primary" />
                      </span>
                    </h1>
                    <p className="text-muted-foreground mt-2 text-base max-w-2xl">
                       Connect and manage your knowledge base. Add websites, files, or database connections to train your AI assistant.
                    </p>
                  </div>
               </header>
               
               {/* Content Grid */}
               <div className="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-6 lg:min-h-0">
                  
                  {/* Left Column: Source Selection & Upload */}
                  <div className="lg:col-span-7 xl:col-span-8 flex flex-col lg:h-full lg:min-h-0 gap-6">
                     <div className="w-full">
                       <SourceSelector 
                         selectedSource={activeSourceType} 
                         onSelect={setActiveSourceType} 
                       />
                     </div>
                     <div className="flex-1 lg:min-h-0">
                       <SourceUploader 
                         activeSource={activeSourceType} 
                         onUpload={handleUpload} 
                       />
                     </div>
                  </div>

                  {/* Right Column: Existing Sources List */}
                  <div className="lg:col-span-5 xl:col-span-4 lg:h-full lg:min-h-0">
                    <SourceList sources={sources} onDelete={handleDelete} />
                  </div>
               </div>

            </div>
          </div>
        </div>
      </div>
    </AuthGuard>
  );
}
