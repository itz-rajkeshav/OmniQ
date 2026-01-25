"use client";
import { useAuth } from "../../../hooks/useAuth";
import { AuthGuard } from "../../../components/AuthGuard";
import Ballpit from "../../../components/Ballpit";
import { useState, useEffect } from "react";
import { SourceSelector } from "../../../components/dashboard/SourceSelector";
import { SourceUploader } from "../../../components/dashboard/SourceUploader";
import { SourceList } from "../../../components/dashboard/SourceList";
import { ArrowLeft, Sparkles } from "lucide-react";
import Link from "next/link";

type SourceType = "website" | "pdf" | "database";

interface Source {
  id: string;
  type: "website" | "pdf" | "database" | "csv" | "url";
  name: string;
  status: "active" | "processing" | "error";
  date: string;
}

interface BackendSource {
  id: string;
  type: "url" | "pdf" | "database" | "csv";
  name: string;
  status: "active" | "processing" | "error";
  date: string;
}

const mapSourceType = (backendType: string): Source["type"] => {
  if (backendType === "url") return "website";
  return backendType as Source["type"];
};

export default function SourcesPage() {
  const { backendToken, userId } = useAuth();
  const [activeSourceType, setActiveSourceType] =
    useState<SourceType>("website");
  const [sources, setSources] = useState<Source[]>([]);
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  useEffect(() => {
    if (!backendToken) return;

    const fetchSources = async () => {
      try {
        const response = await fetch(
          `${process.env.NEXT_PUBLIC_BACKEND_URL}/user-sources`,
          {
            headers: {
              Authorization: `Bearer ${backendToken}`,
            },
          },
        );

        if (response.ok) {
          const data: BackendSource[] = await response.json();
          const mappedSources: Source[] = data.map((source) => ({
            ...source,
            type: mapSourceType(source.type),
          }));
          setSources(mappedSources);
        } else {
          console.error(
            "Failed to fetch sources:",
            response.status,
            response.statusText,
          );
        }
      } catch (error) {
        console.error("Error fetching sources:", error);
      }
    };

    void fetchSources();
  }, [backendToken, refreshTrigger]);

  const handleDelete = async (id: string) => {
    const source = sources.find((s) => s.id === id);

    try {
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_BACKEND_URL}/delete/source`,
        {
          method: "POST",
          headers: {
            Authorization: `Bearer ${backendToken}`,
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            user_id: userId,
            source_title: source.name,
          }),
        },
      );

      if (response.ok) {
        setRefreshTrigger((prev) => prev + 1);
      } else {
        console.error("Failed to delete source:", response.status);
      }
    } catch (error) {
      console.error("Error deleting source:", error);
    }
  };

  const handleSourceUploaded = () => {
    setRefreshTrigger((prev) => prev + 1);
  };

  return (
    <AuthGuard>
      <div className="min-h-screen relative overflow-hidden bg-background">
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
          <div className="flex-1 overflow-y-auto lg:overflow-hidden p-4 md:p-6 lg:p-8">
            <div className="max-w-[1600px] mx-auto h-full flex flex-col gap-6">
              <header className="flex flex-col gap-2 shrink-0">
                <Link
                  href="/dashboard"
                  className="group inline-flex items-center text-sm font-medium text-muted-foreground hover:text-primary mb-2 transition-colors w-fit px-3 py-1.5 -ml-3 rounded-lg hover:bg-primary/5"
                >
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
                    Connect and manage your knowledge base. Add websites, files,
                    or database connections to train your AI assistant.
                  </p>
                </div>
              </header>

              <div className="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-6 lg:min-h-0">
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
                      onUpload={handleSourceUploaded}
                    />
                  </div>
                </div>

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
