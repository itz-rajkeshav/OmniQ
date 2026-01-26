"use client";

import { useAuth } from "../../hooks/useAuth";
import { AuthGuard } from "../../components/AuthGuard";
import Ballpit from "../../components/Ballpit";
import {
  ArrowLeft,
  LogOut,
  Mail,
  TrendingUp,
  Calendar,
  Activity,
} from "lucide-react";
import Link from "next/link";
import { signOut } from "next-auth/react";
import Image from "next/image";
import { useState, useEffect } from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

interface UsageData {
  date: string;
  usage: number;
}

export default function ProfilePage() {
  const { session, backendToken } = useAuth();
  const user = session?.user;

  const [timeRange, setTimeRange] = useState<"7d" | "30d">("7d");
  const [usageData, setUsageData] = useState<UsageData[]>([]);
  const [loading, setLoading] = useState(true);
  const [totalUsage, setTotalUsage] = useState(0);

  useEffect(() => {
    const fetchUsage = async () => {
      if (!backendToken) return;
      setLoading(true);
      try {
        const days = timeRange === "7d" ? 7 : 30;
        const response = await fetch(
          `${process.env.NEXT_PUBLIC_BACKEND_URL}/get/ai-usage?days=${days}`,
          {
            headers: {
              Authorization: `Bearer ${backendToken}`,
              "Content-Type": "application/json",
            },
          },
        );

        if (response.ok) {
          const result = await response.json();
          const rawData = result.data || [];

          const dataMap = new Map<string, number>();
          const today = new Date();

          for (let i = days - 1; i >= 0; i--) {
            const d = new Date();
            d.setDate(today.getDate() - i);
            const dateStr = d.toLocaleDateString("en-US", {
              month: "short",
              day: "numeric",
            });
            dataMap.set(dateStr, 0);
          }

          let currentPeriodTotal = 0;

          rawData.forEach((item: any) => {
            const date = new Date(item.created_at);
            const dateStr = date.toLocaleDateString("en-US", {
              month: "short",
              day: "numeric",
            });
            if (dataMap.has(dateStr)) {
              const current = dataMap.get(dateStr) || 0;
              dataMap.set(dateStr, current + (item.usage_amount || 0));
            }
            if (
              date >= new Date(new Date().setDate(new Date().getDate() - days))
            ) {
              currentPeriodTotal += item.usage_amount || 0;
            }
          });

          const formattedData = Array.from(dataMap.entries()).map(
            ([date, usage]) => ({
              date,
              usage,
            }),
          );

          setUsageData(formattedData);
          setTotalUsage(currentPeriodTotal);
        } else {
          console.error("Failed to fetch usage data:", response.statusText);
        }
      } catch (error) {
        console.error("Failed to fetch usage data", error);
      } finally {
        setLoading(false);
      }
    };

    fetchUsage();
  }, [timeRange, backendToken]);

  const handleSignOut = () => {
    signOut({ callbackUrl: "/heroPage" });
  };

  return (
    <AuthGuard>
      <div className="min-h-screen relative overflow-hidden bg-background">
        <div className="absolute inset-0 z-0 opacity-50">
          <Ballpit
            count={30}
            gravity={0.1}
            friction={0.995}
            wallBounce={0.9}
            followCursor={false}
          />
        </div>

        <div className="relative z-10 container mx-auto px-4 py-8 max-w-5xl flex flex-col min-h-screen">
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

          <main className="flex-1 flex flex-col gap-8 pb-10">
            <div className="w-full bg-card border border-border rounded-xl p-8 shadow-sm">
              <div className="flex flex-col md:flex-row items-center md:items-start gap-8">
                <div className="relative shrink-0">
                  <div className="w-32 h-32 rounded-full border-4 border-background shadow-md overflow-hidden relative">
                    {user?.image ? (
                      <Image
                        src={user.image}
                        alt={user.name || "User"}
                        fill
                        className="object-cover"
                      />
                    ) : (
                      <div className="w-full h-full bg-linear-to-br from-primary to-primary/60 flex items-center justify-center text-primary-foreground text-4xl font-bold">
                        {user?.name?.charAt(0) || "U"}
                      </div>
                    )}
                  </div>
                </div>

                <div className="text-center md:text-left space-y-4 flex-1">
                  <div>
                    <h1 className="text-3xl font-bold text-foreground tracking-tight">
                      {user?.name || "Explorer"}
                    </h1>
                    <p className="text-muted-foreground mt-1 flex items-center justify-center md:justify-start gap-2">
                      <Mail className="w-4 h-4" />
                      {user?.email || "No email provided"}
                    </p>
                  </div>

                  <div className="flex flex-wrap gap-3 justify-center md:justify-start">
                    <span className="px-3 py-1 rounded-full bg-primary/10 text-primary text-xs font-medium border border-primary/20">
                      Free Plan
                    </span>
                  </div>
                </div>

                <button
                  onClick={handleSignOut}
                  className="flex items-center gap-2 px-6 py-2.5 rounded-xl bg-destructive/10 hover:bg-destructive/20 text-destructive font-medium transition-colors border border-destructive/20"
                >
                  <LogOut className="w-4 h-4" />
                  Sign Out
                </button>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-1 flex flex-col gap-6">
                <div className="bg-card border border-border rounded-xl p-6 shadow-sm">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-sm font-medium text-muted-foreground">
                      Total Usage
                    </h3>
                    <TrendingUp className="w-5 h-5 text-primary" />
                  </div>
                  <div className="flex items-baseline gap-2">
                    <span className="text-3xl font-bold text-foreground">
                      {loading ? "..." : totalUsage.toLocaleString()}
                    </span>
                  </div>
                  <p className="text-xs text-muted-foreground mt-2">
                    Requests in selected period
                  </p>
                </div>

                <div className="bg-card border border-border rounded-xl p-6 shadow-sm">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-sm font-medium text-muted-foreground">
                      Active Days
                    </h3>
                    <Calendar className="w-5 h-5 text-primary" />
                  </div>
                  <div className="flex items-baseline gap-2">
                    <span className="text-3xl font-bold text-foreground">
                      {loading
                        ? "..."
                        : usageData.filter((d) => d.usage > 0).length}
                    </span>
                    <span className="text-sm text-muted-foreground font-medium">
                      / {timeRange === "7d" ? "7" : "30"}
                    </span>
                  </div>
                  <p className="text-xs text-muted-foreground mt-2">
                    Days with activity
                  </p>
                </div>
              </div>

              <div className="lg:col-span-2 bg-card border border-border rounded-xl p-8 shadow-sm flex flex-col">
                <div className="flex items-center justify-between mb-8">
                  <div>
                    <h2 className="text-lg font-semibold flex items-center gap-2">
                      <Activity className="w-4 h-4 text-primary" />
                      AI Usage Activity
                    </h2>
                  </div>

                  <div className="flex p-1 rounded-lg bg-muted/50 border border-border">
                    <button
                      onClick={() => setTimeRange("7d")}
                      className={`px-4 py-1 rounded-md text-sm font-medium transition-all duration-200 ${
                        timeRange === "7d"
                          ? "bg-background text-foreground shadow-sm"
                          : "text-muted-foreground hover:text-foreground"
                      }`}
                    >
                      7 Days
                    </button>
                    <button
                      onClick={() => setTimeRange("30d")}
                      className={`px-4 py-1 rounded-md text-sm font-medium transition-all duration-200 ${
                        timeRange === "30d"
                          ? "bg-background text-foreground shadow-sm"
                          : "text-muted-foreground hover:text-foreground"
                      }`}
                    >
                      30 Days
                    </button>
                  </div>
                </div>

                <div className="flex-1 min-h-[300px] w-full">
                  {loading ? (
                    <div className="h-full w-full flex items-center justify-center">
                      <div className="animate-pulse flex flex-col items-center gap-4">
                        <div className="w-8 h-8 rounded-full border-2 border-primary border-t-transparent animate-spin" />
                      </div>
                    </div>
                  ) : (
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart
                        data={usageData}
                        margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
                      >
                        <defs>
                          <linearGradient
                            id="colorUsage"
                            x1="0"
                            y1="0"
                            x2="0"
                            y2="1"
                          >
                            <stop
                              offset="5%"
                              stopColor="#2563eb"
                              stopOpacity={0.2}
                            />
                            <stop
                              offset="95%"
                              stopColor="#2563eb"
                              stopOpacity={0}
                            />
                          </linearGradient>
                        </defs>
                        <CartesianGrid
                          strokeDasharray="3 3"
                          vertical={false}
                          stroke="hsl(var(--border))"
                        />
                        <XAxis
                          dataKey="date"
                          axisLine={false}
                          tickLine={false}
                          tick={{
                            fill: "hsl(var(--muted-foreground))",
                            fontSize: 12,
                          }}
                          dy={10}
                          minTickGap={30}
                        />
                        <YAxis
                          axisLine={false}
                          tickLine={false}
                          tick={{
                            fill: "hsl(var(--muted-foreground))",
                            fontSize: 12,
                          }}
                        />
                        <Tooltip
                          contentStyle={{
                            backgroundColor: "hsl(var(--popover))",
                            border: "1px solid hsl(var(--border))",
                            borderRadius: "8px",
                            boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)",
                            color: "hsl(var(--popover-foreground))",
                          }}
                          itemStyle={{ color: "hsl(var(--primary))" }}
                          cursor={{
                            stroke: "hsl(var(--primary))",
                            strokeWidth: 1,
                          }}
                        />
                        <Area
                          type="monotone"
                          dataKey="usage"
                          stroke="#2563eb"
                          strokeWidth={2}
                          fillOpacity={1}
                          fill="url(#colorUsage)"
                          animationDuration={1000}
                        />
                      </AreaChart>
                    </ResponsiveContainer>
                  )}
                </div>
              </div>
            </div>

            <div className="mt-8 text-center">
              <p className="text-sm text-muted-foreground opacity-50">
                Analytics are updated in real-time.
              </p>
            </div>
          </main>
        </div>
      </div>
    </AuthGuard>
  );
}
