import NextAuth, { NextAuthOptions, Session } from "next-auth";
import GoogleProvider from "next-auth/providers/google";
import { JWT } from "next-auth/jwt";

interface ExtendedSession extends Session {
  backendToken?: string;
  user?: {
    id: string;
    email?: string | null;
    name?: string | null;
    image?: string | null;
  };
}

interface ExtendedToken extends JWT {
  accessToken?: string;
  idToken?: string;
  provider?: string;
  userId?: string;
  backendToken?: string;
}

export const authOptions: NextAuthOptions = {
  providers: [
    GoogleProvider({
      clientId: process.env.GOOGLE_CLIENT_ID!,
      clientSecret: process.env.GOOGLE_CLIENT_SECRET!,
    }),
  ],
  callbacks: {
    async jwt({ token, account, user }): Promise<ExtendedToken> {
      const extendedToken = token as ExtendedToken;
      
      if (account && user) {
        extendedToken.accessToken = account.access_token;
        extendedToken.idToken = account.id_token;
        extendedToken.provider = account.provider;
        extendedToken.userId = user.id;
        
        if (account.id_token) {
          try {
            const response = await fetch(`${process.env.NEXT_PUBLIC_BACKEND_URL}/auth/google`, {
              method: "POST",
              headers: {
                "Content-Type": "application/json",
              },
              body: JSON.stringify({
                id_token: account.id_token,
                email: user.email,
                name: user.name,
              }),
            });

            if (response.ok) {
              const data = await response.json();
              extendedToken.backendToken = data.token;
              // console.log("Extended token:", extendedToken);
            }
          } catch (error) {
            console.error("Failed to authenticate with backend:", error);
          }
        }
      }
      
      return extendedToken;
    },
    
    async session({ session, token }): Promise<ExtendedSession> {
      const extendedSession = session as ExtendedSession;
      const extendedToken = token as ExtendedToken;
      
      if (extendedToken) {
        extendedSession.backendToken = extendedToken.backendToken;
        extendedSession.user = {
          ...session.user,
          id: extendedToken.userId as string,
        };
      }
      
      return extendedSession;
    },
  },
  session: {
    strategy: "jwt",
    maxAge: 7 * 24 * 60 * 60, 
  },
  secret: process.env.NEXTAUTH_SECRET,
};

const handler = NextAuth(authOptions);

export { handler as GET, handler as POST };
