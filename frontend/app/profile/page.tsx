"use client";

import { useAuth } from "../../hooks/useAuth";
import { AuthGuard } from "../../components/AuthGuard";
import Ballpit from "../../components/Ballpit";
import { ArrowLeft, LogOut, MessageSquare, User, Mail, Sparkles } from "lucide-react";
import Link from "next/link";
import { signOut } from "next-auth/react";
import Image from "next/image";

export default function ProfilePage() {
  const { session } = useAuth();
  const user = session?.user;

  // Mock stats
  const stats = [
    {
      label: "Chats Started",
      value: "12",
      icon: MessageSquare,
      color: "text-blue-500",
      bg: "bg-blue-500/10",
    },
    {
      label: "Sources Linked",
      value: "4",
      icon: Sparkles,
      color: "text-purple-500",
      bg: "bg-purple-500/10",
    },
  ];

  return (
    <AuthGuard>
      <div className="min-h-screen relative overflow-hidden bg-background">
        {/* Background Animation */}
        <div className="absolute inset-0 z-0 opacity-30">
          <Ballpit
            count={20}
            gravity={0.05}
            friction={0.99}
            wallBounce={0.95}
            followCursor={false}
          />
        </div>

        <div className="relative z-10 container mx-auto px-4 py-8 max-w-4xl h-screen flex flex-col">
          {/* Header */}
          <header className="mb-8 flex items-center justify-between">
            <Link 
              href="/dashboard" 
              className="flex items-center gap-2 text-muted-foreground hover:text-primary transition-colors group"
            >
              <div className="p-2 rounded-lg bg-secondary/50 group-hover:bg-secondary transition-colors">
                <ArrowLeft className="w-5 h-5" />
              </div>
              <span className="font-medium">Back to Dashboard</span>
            </Link>
          </header>

          <main className="flex-1 flex flex-col gap-6">
            {/* Profile Card */}
            <div className="w-full bg-card/40 backdrop-blur-xl border border-border/50 rounded-3xl p-8 shadow-2xl relative overflow-hidden group">
              <div className="absolute inset-0 bg-gradient-to-br from-primary/5 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
              
              <div className="relative z-10 flex flex-col md:flex-row items-center gap-8">
                {/* Avatar */}
                <div className="relative shrink-0">
                  <div className="w-32 h-32 rounded-full border-4 border-background shadow-xl overflow-hidden relative">
                    {user?.image ? (
                        <Image 
                            src={user.image} 
                            alt={user.name || "User"} 
                            fill
                            className="object-cover"
                        />
                    ) : (
                        <div className="w-full h-full bg-linear-to-br from-primary to-purple-600 flex items-center justify-center text-primary-foreground text-4xl font-bold">
                            {user?.name?.charAt(0) || "U"}
                        </div>
                    )}
                  </div>
                  <div className="absolute bottom-1 right-1 w-6 h-6 bg-green-500 border-4 border-background rounded-full" />
                </div>

                {/* User Info */}
                <div className="text-center md:text-left space-y-2 flex-1">
                  <h1 className="text-3xl font-bold bg-linear-to-r from-foreground to-foreground/70 bg-clip-text text-transparent">
                    {user?.name || "Explorer"}
                  </h1>
                  <div className="flex flex-col md:flex-row gap-3 items-center md:items-start text-muted-foreground">
                    <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-secondary/50 border border-secondary">
                        <Mail className="w-3.5 h-3.5" />
                        <span className="text-sm">{user?.email || "No email provided"}</span>
                    </div>
                  </div>
                </div>

                {/* Sign Out Button */}
                <button
                    onClick={() => signOut({ callbackUrl: "/heroPage" })}
                    className="flex items-center gap-2 px-6 py-3 rounded-xl bg-red-500/10 hover:bg-red-500/20 text-red-500 font-medium transition-all duration-300 border border-red-500/20 hover:border-red-500/40"
                >
                    <LogOut className="w-4 h-4" />
                    Sign Out
                </button>
              </div>
            </div>

            {/* Usage Stats Section */}
            <div className="grid grid-cols-1 gap-6">
                <div className="bg-card/40 backdrop-blur-xl border border-border/50 rounded-3xl p-8 shadow-2xl">
                    <div className="flex items-center justify-between mb-6">
                        <div className="flex items-center gap-3">
                            <div className="p-2.5 rounded-lg bg-primary/10 text-primary">
                                <Sparkles className="w-5 h-5" />
                            </div>
                            <h2 className="text-xl font-semibold">Usage Overview</h2>
                        </div>
                        <span className="px-3 py-1 rounded-full bg-green-500/10 text-green-500 text-xs font-medium border border-green-500/20">
                            Active Plan: Free
                        </span>
                    </div>

                    <div className="space-y-6">
                        {/* Monthly Requests Meter */}
                        <div className="space-y-3">
                            <div className="flex items-end justify-between">
                                <div>
                                    <p className="text-sm text-muted-foreground font-medium mb-1">Total Requests</p>
                                    <div className="flex items-baseline gap-2">
                                        <span className="text-4xl font-bold text-foreground">12</span>
                                        <span className="text-sm text-muted-foreground">/ 100 limit</span>
                                    </div>
                                </div>
                                <div className="text-right">
                                    <p className="text-sm font-medium text-foreground">12%</p>
                                    <p className="text-xs text-muted-foreground">Used</p>
                                </div>
                            </div>
                            
                            {/* Progress Bar */}
                            <div className="h-4 w-full bg-secondary/50 rounded-full overflow-hidden p-1">
                                <div 
                                    className="h-full bg-gradient-to-r from-primary to-purple-500 rounded-full transition-all duration-1000 ease-out" 
                                    style={{ width: "12%" }} 
                                />
                            </div>
                            <p className="text-xs text-muted-foreground">
                                Requests reset on <span className="text-foreground font-medium">Feb 1, 2026</span>
                            </p>
                        </div>
                    </div>
                </div>
            </div>
            
            {/* History Section Hint */}
            <div className="mt-8 text-center">
                 <p className="text-sm text-muted-foreground opacity-60">
                    Your full chat history and preferences will be available here soon.
                 </p>
            </div>
          </main>
        </div>
      </div>
    </AuthGuard>
  );
}
