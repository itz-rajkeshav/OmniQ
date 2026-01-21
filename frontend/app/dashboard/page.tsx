"use client";
import { useAuth } from "../../hooks/useAuth";
import { AuthGuard } from "../../components/AuthGuard";

export default function Dashboard() {
  const { session} = useAuth();

  return (
    <AuthGuard>
        <div>   
            <h2 className="text-2xl font-semibold mb-4">Welcome, {session?.user?.name || "User"}!</h2>
        </div>

    </AuthGuard>
  );
}
