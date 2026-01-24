import { useSession } from "next-auth/react";
import { isTokenExpired, getUserIdFromToken } from "../lib/tokenUtils";

interface ExtendedSession {
  backendToken?: string;
  user?: {
    id: string;
    email?: string | null;
    name?: string | null;
    image?: string | null;
  };
}

export function useAuth() {
  const { data: session, status } = useSession();
  
  const extSession = session as ExtendedSession;
  const backendToken = extSession?.backendToken;
  const userId = getUserIdFromToken(backendToken);
  
  const isAuthenticated = status === "authenticated" && !!session;
  const isTokenValid = backendToken && !isTokenExpired(backendToken);
  
  return {
    session: extSession,
    status,
    backendToken,
    userId,
    isAuthenticated,
    isTokenValid,
    isLoading: status === "loading",
  };
}
