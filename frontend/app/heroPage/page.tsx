"use client";
import { signIn, useSession } from "next-auth/react";
import Ballpit from "../../components/Ballpit";
import { Lightbulb, Blocks, Shield } from "lucide-react";
import Button from "../../components/SignInButton";
import { useRouter } from "next/navigation";
import { useEffect } from "react";

export default function HeroPage() {
  const { data: session, status } = useSession();
  const router = useRouter();

  useEffect(() => {
    if (status === "authenticated" && session) {
      router.push("/dashboard");
    }
  }, [session, status, router]);

  if (status === "loading") {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-xl">Loading...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen relative overflow-hidden">
      <div className="absolute top-10 left-4 sm:top-8 sm:left-8 md:top-12 md:left-12 z-20">
        <div className="backdrop-blur-sm bg-background/40 border border-border/50 rounded-xl sm:rounded-2xl px-4 py-2 sm:px-6 sm:py-3">
          <h2 className="text-xl sm:text-2xl font-bold text-foreground">
            OmniQ
          </h2>
        </div>
      </div>

      <div className="absolute inset-0 z-0">
        <Ballpit
          count={50}
          gravity={0.12}
          friction={0.9975}
          wallBounce={0.95}
          followCursor={true}
        />
      </div>

      <div className="relative z-10 flex flex-col items-center justify-center px-4 sm:px-6 mt-20 sm:mt-24 py-12 sm:py-16 md:py-20 min-h-screen">
        <div className="max-w-4xl mx-auto text-center mb-12 sm:mb-16  md:mb-20 w-full">
          <div className="backdrop-blur-sm bg-background/30 rounded-2xl sm:rounded-3xl p-6 sm:p-8 md:p-12 border border-border/50">
            <h1 className="text-3xl sm:text-4xl md:text-5xl lg:text-6xl font-bold mb-4 sm:mb-6 bg-linear-to-r from-foreground to-foreground/70 bg-clip-text text-transparent">
              Ask Anything. Get Answers from All Your Knowledge.
            </h1>
            <p className="text-base sm:text-lg md:text-xl text-muted-foreground mb-6 sm:mb-8 max-w-2xl mx-auto">
              Connect PDFs, websites, and databases.{" "}
              <span className="text-foreground font-bold">OmniQ</span> finds
              answers across all your sources — instantly.
            </p>
            <Button
              className="bg-primary text-primary-foreground w-40 h-20 rounded-full text-base sm:text-lg font-semibold hover:opacity-90 transition-opacity"
              onClick={() => {
                signIn("google", { callbackUrl: "/dashboard" });
              }}
            >
              Sign In
            </Button>
            <p className="text-sm text-muted-foreground mt-6">
              Your knowledge. One AI assistant.
            </p>
          </div>
        </div>

        <div className="max-w-6xl mx-auto w-full px-2 sm:px-0">
          <h2 className="text-2xl sm:text-3xl md:text-4xl font-bold text-center mb-8 sm:mb-10 md:mb-12 text-foreground">
            Unlock the Power of Your Data
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4 sm:gap-6 md:gap-8">
            <div className="backdrop-blur-sm bg-card/40 border border-border/50 rounded-xl sm:rounded-2xl p-6 sm:p-8 text-center hover:bg-card/60 transition-colors">
              <div className="flex justify-center mb-3 sm:mb-4">
                <Lightbulb
                  className="w-10 h-10 sm:w-12 sm:h-12 text-primary"
                  strokeWidth={1.5}
                />
              </div>
              <h3 className="text-lg sm:text-xl font-semibold mb-2 sm:mb-3 text-card-foreground">
                Instant Insights
              </h3>
              <p className="text-sm sm:text-base text-muted-foreground">
                Quickly get answers from diverse data sources, saving hours of
                manual research.
              </p>
            </div>

            <div className="backdrop-blur-sm bg-card/40 border border-border/50 rounded-xl sm:rounded-2xl p-6 sm:p-8 text-center hover:bg-card/60 transition-colors">
              <div className="flex justify-center mb-3 sm:mb-4">
                <Blocks
                  className="w-10 h-10 sm:w-12 sm:h-12 text-primary"
                  strokeWidth={1.5}
                />
              </div>
              <h3 className="text-lg sm:text-xl font-semibold mb-2 sm:mb-3 text-card-foreground">
                Seamless Integration
              </h3>
              <p className="text-sm sm:text-base text-muted-foreground">
                Connect effortlessly with your existing PDFs, websites, and
                proprietary databases.
              </p>
            </div>

            <div className="backdrop-blur-sm bg-card/40 border border-border/50 rounded-xl sm:rounded-2xl p-6 sm:p-8 text-center hover:bg-card/60 transition-colors sm:col-span-2 md:col-span-1">
              <div className="flex justify-center mb-3 sm:mb-4">
                <Shield
                  className="w-10 h-10 sm:w-12 sm:h-12 text-primary"
                  strokeWidth={1.5}
                />
              </div>
              <h3 className="text-lg sm:text-xl font-semibold mb-2 sm:mb-3 text-card-foreground">
                Secure & Private
              </h3>
              <p className="text-sm sm:text-base text-muted-foreground">
                Your knowledge is safe with enterprise-grade security and
                compliance protocols.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
