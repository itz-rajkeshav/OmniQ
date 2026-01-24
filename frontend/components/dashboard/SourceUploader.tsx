import React, { useState, useEffect } from "react";
import {
  Upload,
  Link,
  Database,
  FileText,
  Server,
  LayoutTemplate,
} from "lucide-react";
import { useAuth } from "../../hooks/useAuth";

type SourceType = "website" | "pdf" | "database";
type DatabaseType = "mongodb" | "postgresql" | "mysql";

interface UploadData {
  type: string;
  content: string;
  dbType?: DatabaseType;
  file?: File;
  response?: Record<string, unknown>;
}

interface SourceUploaderProps {
  activeSource: SourceType;
  onUpload?: (data?: UploadData) => void;
}

export const SourceUploader: React.FC<SourceUploaderProps> = ({
  activeSource,
  onUpload,
}) => {
  const { backendToken, userId } = useAuth();
  const [url, setUrl] = useState("");

  const [mongoConnectionString, setMongoConnectionString] = useState("");
  const [postgresConnectionString, setPostgresConnectionString] = useState("");
  const [mysqlConnectionString, setMysqlConnectionString] = useState("");

  const [mongoDatabaseName, setMongoDatabaseName] = useState("");
  const [mongoCollectionName, setMongoCollectionName] = useState("");
  const [postgresTableName, setPostgresTableName] = useState("");
  const [mysqlDatabaseName, setMysqlDatabaseName] = useState("");
  const [mysqlTableName, setMysqlTableName] = useState("");

  const [dbType, setDbType] = useState<DatabaseType>("postgresql");
  const [file, setFile] = useState<File | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setError(null);
  }, [activeSource, dbType]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError(null);

    try {
      if (activeSource === "website" && url) {
        const response = await fetch(
          `${process.env.NEXT_PUBLIC_BACKEND_URL}/website/embeddings/upsert`,
          {
            method: "POST",
            body: JSON.stringify({
              user_id: userId,
              url: url,
            }),
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${backendToken}`,
            },
          },
        );

        if (!response.ok) {
          const errorData = await response.json();
          throw new Error(errorData.detail || "Failed to crawl website");
        }

        const data = await response.json();
        setUrl("");

        if (onUpload) {
          onUpload({ type: "website", content: url, response: data });
        }
      } else if (activeSource === "database") {
        let endpoint = "";
        const requestBody: Record<string, unknown> = {
          user_id: userId,
          limit: 1000,
        };

        if (dbType === "mongodb") {
          if (
            !mongoConnectionString ||
            !mongoDatabaseName ||
            !mongoCollectionName
          ) {
            throw new Error("Please fill in all MongoDB fields");
          }
          endpoint = "/database/embeddings/upsert-mongo";

          requestBody.mongo_url = mongoConnectionString;
          requestBody.database_name = mongoDatabaseName;
          requestBody.collection_name = mongoCollectionName;
        } else if (dbType === "postgresql") {
          if (!postgresConnectionString || !postgresTableName) {
            throw new Error("Please fill in all PostgreSQL fields");
          }
          endpoint = "/database/embeddings/upsert-postgres";

          requestBody.postgress_url = postgresConnectionString;
          requestBody.table_name = postgresTableName;
        } else if (dbType === "mysql") {
          if (!mysqlConnectionString || !mysqlDatabaseName || !mysqlTableName) {
            throw new Error("Please fill in all MySQL fields");
          }
          endpoint = "/database/embeddings/upsert-mysql";

          requestBody.mysql_url = mysqlConnectionString;
          requestBody.database_name = mysqlDatabaseName;
          requestBody.table_name = mysqlTableName;
        }

        const response = await fetch(
          `${process.env.NEXT_PUBLIC_BACKEND_URL}${endpoint}`,
          {
            method: "POST",
            body: JSON.stringify(requestBody),
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${backendToken}`,
            },
          },
        );

        if (!response.ok) {
          const errorData = await response.json();
          throw new Error(errorData.detail || "Failed to connect to database");
        }

        const data = await response.json();

        if (dbType === "mongodb") {
          setMongoConnectionString("");
          setMongoDatabaseName("");
          setMongoCollectionName("");
        } else if (dbType === "postgresql") {
          setPostgresConnectionString("");
          setPostgresTableName("");
        } else if (dbType === "mysql") {
          setMysqlConnectionString("");
          setMysqlDatabaseName("");
          setMysqlTableName("");
        }
      } else if (activeSource === "pdf" && file) {
        const fileExtension = file.name.split(".").pop()?.toLowerCase();

        if (fileExtension === "csv") {
          const formData = new FormData();
          formData.append("file", file);

          const uploadResponse = await fetch(
            `${process.env.NEXT_PUBLIC_BACKEND_URL}/csv/upload/csv`,
            {
              method: "POST",
              body: formData,
              headers: {
                Authorization: `Bearer ${backendToken}`,
              },
            },
          );

          if (!uploadResponse.ok) {
            const errorData = await uploadResponse.json();
            throw new Error(errorData.detail || "Failed to upload CSV");
          }

          const uploadData = await uploadResponse.json();

          const upsertResponse = await fetch(
            `${process.env.NEXT_PUBLIC_BACKEND_URL}/csv/embeddings/upsert`,
            {
              method: "POST",
              body: JSON.stringify({
                user_id: userId,
                file_id: uploadData.file_id,
              }),
              headers: {
                "Content-Type": "application/json",
                Authorization: `Bearer ${backendToken}`,
              },
            },
          );

          if (!upsertResponse.ok) {
            const errorData = await upsertResponse.json();
            throw new Error(
              errorData.detail || "Failed to process CSV embeddings",
            );
          }

          const data = await upsertResponse.json();

          if (onUpload) {
            onUpload({ type: "pdf", content: file.name, file, response: data });
          }
        } else {
          const formData = new FormData();
          formData.append("file", file);

          const uploadResponse = await fetch(
            `${process.env.NEXT_PUBLIC_BACKEND_URL}/pdf/upload/pdf`,
            {
              method: "POST",
              body: formData,
              headers: {
                Authorization: `Bearer ${backendToken}`,
              },
            },
          );

          if (!uploadResponse.ok) {
            const errorData = await uploadResponse.json();
            throw new Error(errorData.detail || "Failed to upload PDF");
          }

          const uploadData = await uploadResponse.json();

          const embedResponse = await fetch(
            `${process.env.NEXT_PUBLIC_BACKEND_URL}/pdf/embed/pdf`,
            {
              method: "POST",
              body: JSON.stringify({
                file_id: uploadData.file_id,
              }),
              headers: {
                "Content-Type": "application/json",
                Authorization: `Bearer ${backendToken}`,
              },
            },
          );

          if (!embedResponse.ok) {
            const errorData = await embedResponse.json();
            throw new Error(errorData.detail || "Failed to embed PDF");
          }

          const embedData = await embedResponse.json();

          const upsertResponse = await fetch(
            `${process.env.NEXT_PUBLIC_BACKEND_URL}/pdf/embeddings/upsert`,
            {
              method: "POST",
              body: JSON.stringify({
                user_id: userId,
                source_id: uploadData.file_id,
                file_title: file.name,
                chunks: embedData.chunks,
                embeddings: embedData.embeddings,
                source_type: "pdf",
              }),
              headers: {
                "Content-Type": "application/json",
                Authorization: `Bearer ${backendToken}`,
              },
            },
          );

          if (!upsertResponse.ok) {
            const errorData = await upsertResponse.json();
            throw new Error(
              errorData.detail || "Failed to upsert PDF embeddings",
            );
          }

          const data = await upsertResponse.json();

          if (onUpload) {
            onUpload({ type: "pdf", content: file.name, file, response: data });
          }
        }

        setFile(null);
      }
    } catch (err) {
      console.error("Error uploading source:", err);
      setError(
        err instanceof Error
          ? err.message
          : "An error occurred while uploading",
      );
    } finally {
      setIsLoading(false);
    }
  };

  const isFormValid = () => {
    if (activeSource === "website") return !!url;
    if (activeSource === "pdf") return !!file;
    if (activeSource === "database") {
      if (dbType === "mongodb") {
        return !!(
          mongoConnectionString &&
          mongoDatabaseName &&
          mongoCollectionName
        );
      } else if (dbType === "postgresql") {
        return !!(postgresConnectionString && postgresTableName);
      } else if (dbType === "mysql") {
        return !!(mysqlConnectionString && mysqlDatabaseName && mysqlTableName);
      }
    }
    return false;
  };

  return (
    <div className="backdrop-blur-md bg-card/40 border border-border/50 rounded-2xl p-6 shadow-sm h-full flex flex-col">
      <h3 className="text-xl font-semibold mb-6 flex items-center text-foreground/90">
        {activeSource === "website" && (
          <div className="p-2 bg-blue-500/10 rounded-lg mr-3">
            <Link className="w-5 h-5 text-blue-500" />
          </div>
        )}
        {activeSource === "pdf" && (
          <div className="p-2 bg-orange-500/10 rounded-lg mr-3">
            <Upload className="w-5 h-5 text-orange-500" />
          </div>
        )}
        {activeSource === "database" && (
          <div className="p-2 bg-purple-500/10 rounded-lg mr-3">
            <Database className="w-5 h-5 text-purple-500" />
          </div>
        )}
        Add{" "}
        {activeSource === "website"
          ? "Website"
          : activeSource === "database"
            ? "Database"
            : "Document"}{" "}
        Source
      </h3>

      <div className="flex-1">
        <form onSubmit={handleSubmit} className="space-y-6">
          {activeSource === "website" && (
            <div>
              <label className="block text-sm font-medium mb-2 text-muted-foreground">
                Website URL
              </label>
              <input
                type="url"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="https://example.com"
                className="w-full px-4 py-3 rounded-xl bg-background/50 border border-border focus:ring-2 focus:ring-primary/50 outline-none transition-all placeholder:text-muted-foreground/40"
                required
              />
              <p className="text-xs text-muted-foreground mt-2 ml-1">
                We&apos;ll crawl this website to extract knowledge.
              </p>
            </div>
          )}

          {activeSource === "database" && (
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-3 text-muted-foreground">
                  Database Type
                </label>
                <div className="grid grid-cols-3 gap-3">
                  <button
                    type="button"
                    onClick={() => setDbType("mongodb")}
                    className={`flex flex-col items-center justify-center p-3 rounded-xl border transition-all duration-200 ${
                      dbType === "mongodb"
                        ? "bg-green-500/10 border-green-500/50 text-green-600"
                        : "bg-background/30 border-border hover:bg-background/50 hover:border-primary/30 text-muted-foreground"
                    }`}
                  >
                    <Server className="w-6 h-6 mb-2" />
                    <span className="text-xs font-medium">MongoDB</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => setDbType("postgresql")}
                    className={`flex flex-col items-center justify-center p-3 rounded-xl border transition-all duration-200 ${
                      dbType === "postgresql"
                        ? "bg-blue-500/10 border-blue-500/50 text-blue-600"
                        : "bg-background/30 border-border hover:bg-background/50 hover:border-primary/30 text-muted-foreground"
                    }`}
                  >
                    <Database className="w-6 h-6 mb-2" />
                    <span className="text-xs font-medium">PostgreSQL</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => setDbType("mysql")}
                    className={`flex flex-col items-center justify-center p-3 rounded-xl border transition-all duration-200 ${
                      dbType === "mysql"
                        ? "bg-orange-500/10 border-orange-500/50 text-orange-600"
                        : "bg-background/30 border-border hover:bg-background/50 hover:border-primary/30 text-muted-foreground"
                    }`}
                  >
                    <LayoutTemplate className="w-6 h-6 mb-2" />
                    <span className="text-xs font-medium">MySQL</span>
                  </button>
                </div>
              </div>

              {dbType === "mongodb" && (
                <>
                  <div>
                    <label className="block text-sm font-medium mb-2 text-muted-foreground">
                      MongoDB Connection String
                    </label>
                    <input
                      type="text"
                      value={mongoConnectionString}
                      onChange={(e) => setMongoConnectionString(e.target.value)}
                      placeholder="mongodb+srv://username:password@cluster.mongodb.net/"
                      className="w-full px-4 py-3 rounded-xl bg-background/50 border border-border focus:ring-2 focus:ring-primary/50 outline-none transition-all font-mono text-sm placeholder:text-muted-foreground/40"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium mb-2 text-muted-foreground">
                      Database Name
                    </label>
                    <input
                      type="text"
                      value={mongoDatabaseName}
                      onChange={(e) => setMongoDatabaseName(e.target.value)}
                      placeholder="Chatify"
                      className="w-full px-4 py-3 rounded-xl bg-background/50 border border-border focus:ring-2 focus:ring-primary/50 outline-none transition-all placeholder:text-muted-foreground/40"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium mb-2 text-muted-foreground">
                      Collection Name
                    </label>
                    <input
                      type="text"
                      value={mongoCollectionName}
                      onChange={(e) => setMongoCollectionName(e.target.value)}
                      placeholder="users"
                      className="w-full px-4 py-3 rounded-xl bg-background/50 border border-border focus:ring-2 focus:ring-primary/50 outline-none transition-all placeholder:text-muted-foreground/40"
                      required
                    />
                  </div>
                </>
              )}

              {dbType === "postgresql" && (
                <>
                  <div>
                    <label className="block text-sm font-medium mb-2 text-muted-foreground">
                      PostgreSQL Connection String
                    </label>
                    <input
                      type="text"
                      value={postgresConnectionString}
                      onChange={(e) =>
                        setPostgresConnectionString(e.target.value)
                      }
                      placeholder="postgresql://user:password@localhost:5432/mydb"
                      className="w-full px-4 py-3 rounded-xl bg-background/50 border border-border focus:ring-2 focus:ring-primary/50 outline-none transition-all font-mono text-sm placeholder:text-muted-foreground/40"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium mb-2 text-muted-foreground">
                      Table Name
                    </label>
                    <input
                      type="text"
                      value={postgresTableName}
                      onChange={(e) => setPostgresTableName(e.target.value)}
                      placeholder="user_sources"
                      className="w-full px-4 py-3 rounded-xl bg-background/50 border border-border focus:ring-2 focus:ring-primary/50 outline-none transition-all placeholder:text-muted-foreground/40"
                      required
                    />
                  </div>
                </>
              )}

              {dbType === "mysql" && (
                <>
                  <div>
                    <label className="block text-sm font-medium mb-2 text-muted-foreground">
                      MySQL Connection String
                    </label>
                    <input
                      type="text"
                      value={mysqlConnectionString}
                      onChange={(e) => setMysqlConnectionString(e.target.value)}
                      placeholder="mysql://user:password@localhost:3306"
                      className="w-full px-4 py-3 rounded-xl bg-background/50 border border-border focus:ring-2 focus:ring-primary/50 outline-none transition-all font-mono text-sm placeholder:text-muted-foreground/40"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium mb-2 text-muted-foreground">
                      Database Name
                    </label>
                    <input
                      type="text"
                      value={mysqlDatabaseName}
                      onChange={(e) => setMysqlDatabaseName(e.target.value)}
                      placeholder="mydb"
                      className="w-full px-4 py-3 rounded-xl bg-background/50 border border-border focus:ring-2 focus:ring-primary/50 outline-none transition-all placeholder:text-muted-foreground/40"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium mb-2 text-muted-foreground">
                      Table Name
                    </label>
                    <input
                      type="text"
                      value={mysqlTableName}
                      onChange={(e) => setMysqlTableName(e.target.value)}
                      placeholder="user_sources"
                      className="w-full px-4 py-3 rounded-xl bg-background/50 border border-border focus:ring-2 focus:ring-primary/50 outline-none transition-all placeholder:text-muted-foreground/40"
                      required
                    />
                  </div>
                </>
              )}
            </div>
          )}

          {activeSource === "pdf" && (
            <div>
              <label className="block text-sm font-medium mb-2 text-muted-foreground">
                Upload Document
              </label>
              <div className="border-2 border-dashed border-border rounded-xl p-8 text-center hover:border-primary/50 hover:bg-primary/5 transition-all cursor-pointer group">
                <input
                  type="file"
                  accept=".pdf,.csv,.txt"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                  className="hidden"
                  id="file-upload"
                />
                <label
                  htmlFor="file-upload"
                  className="cursor-pointer flex flex-col items-center w-full h-full"
                >
                  <div className="p-4 bg-background rounded-full shadow-sm mb-4 group-hover:scale-110 transition-transform duration-300">
                    <FileText className="w-8 h-8 text-primary/80" />
                  </div>
                  <span className="text-foreground font-medium mb-1">
                    {file ? file.name : "Click to upload or drag and drop"}
                  </span>
                  <span className="text-xs text-muted-foreground">
                    PDF, CSV, TXT up to 10MB
                  </span>
                </label>
              </div>
            </div>
          )}

          {error && (
            <div className="p-4 bg-red-500/10 border border-red-500/50 rounded-xl text-red-600 text-sm">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={isLoading || !isFormValid()}
            className="w-full py-3.5 bg-primary text-primary-foreground rounded-xl font-medium hover:opacity-90 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg shadow-primary/25 mt-4"
          >
            {isLoading ? (
              <span className="flex items-center justify-center">
                <svg
                  className="animate-spin -ml-1 mr-3 h-5 w-5 text-primary-foreground"
                  xmlns="http://www.w3.org/2000/svg"
                  fill="none"
                  viewBox="0 0 24 24"
                >
                  <circle
                    className="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth="4"
                  ></circle>
                  <path
                    className="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                  ></path>
                </svg>
                Processing...
              </span>
            ) : activeSource === "website" ? (
              "Crawl Website"
            ) : activeSource === "database" ? (
              "Connect Database"
            ) : (
              "Upload Document"
            )}
          </button>
        </form>
      </div>
    </div>
  );
};
