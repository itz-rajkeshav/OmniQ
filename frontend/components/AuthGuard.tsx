"use client";
import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { signOut } from "next-auth/react";
import { useAuth } from "../hooks/useAuth";

interface AuthGuardProps {
  children: React.ReactNode;
  redirectTo?: string;
}

export function AuthGuard({ children, redirectTo = "/heroPage" }: AuthGuardProps) {
  const { isAuthenticated, isTokenValid, isLoading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (isLoading) return;

    if (!isAuthenticated) {
      router.push(redirectTo);
      return;
    }

    if (!isTokenValid) {
      signOut({ callbackUrl: redirectTo });
      return;
    }
  }, [isAuthenticated, isTokenValid, isLoading, router, redirectTo]);

  useEffect(() => {
    if (!isAuthenticated || !isTokenValid) return;

    const interval = setInterval(() => {
      if (!isTokenValid) {
        signOut({ callbackUrl: redirectTo });
      }
    }, 60000);

    return () => clearInterval(interval);
  }, [isAuthenticated, isTokenValid, redirectTo]);

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-xl">Loading..</div>
      </div>
    );
  }

  if (!isAuthenticated || !isTokenValid) {
    return null;
  }

  return <>{children}</>;
}
