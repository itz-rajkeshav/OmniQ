import React, { useState } from 'react';
import { Upload, Link, Database, FileText, Server, HardDrive, LayoutTemplate } from 'lucide-react';

type SourceType = 'website' | 'pdf' | 'database';
type DatabaseType = 'mongodb' | 'postgresql' | 'mysql';

interface SourceUploaderProps {
  activeSource: SourceType;
  onUpload: (data: any) => void;
}

export const SourceUploader: React.FC<SourceUploaderProps> = ({ activeSource, onUpload }) => {
  const [url, setUrl] = useState('');
  const [connectionString, setConnectionString] = useState('');
  const [dbType, setDbType] = useState<DatabaseType>('postgresql');
  const [file, setFile] = useState<File | null>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (activeSource === 'website' && url) {
      onUpload({ type: 'website', content: url });
      setUrl('');
    } else if (activeSource === 'database' && connectionString) {
      onUpload({ type: 'database', content: connectionString, dbType });
      setConnectionString('');
    } else if (activeSource === 'pdf' && file) {
      onUpload({ type: 'pdf', content: file.name, file });
      setFile(null);
    }
  };

  const getDbPlaceholder = () => {
    switch (dbType) {
      case 'mongodb': return 'mongodb://username:password@host:port/database';
      case 'postgresql': return 'postgresql://user:password@localhost:5432/mydb';
      case 'mysql': return 'mysql://user:password@localhost:3306/mydb';
    }
  };

  return (
    <div className="backdrop-blur-md bg-card/40 border border-border/50 rounded-2xl p-6 shadow-sm h-full flex flex-col">
      <h3 className="text-xl font-semibold mb-6 flex items-center text-foreground/90">
        {activeSource === 'website' && <div className="p-2 bg-blue-500/10 rounded-lg mr-3"><Link className="w-5 h-5 text-blue-500" /></div>}
        {activeSource === 'pdf' && <div className="p-2 bg-orange-500/10 rounded-lg mr-3"><Upload className="w-5 h-5 text-orange-500" /></div>}
        {activeSource === 'database' && <div className="p-2 bg-purple-500/10 rounded-lg mr-3"><Database className="w-5 h-5 text-purple-500" /></div>}
        Add {activeSource === 'website' ? 'Website' : activeSource === 'database' ? 'Database' : 'Document'} Source
      </h3>

      <div className="flex-1">
      <form onSubmit={handleSubmit} className="space-y-6">
        {activeSource === 'website' && (
          <div>
            <label className="block text-sm font-medium mb-2 text-muted-foreground">Website URL</label>
            <input
              type="url"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://example.com"
              className="w-full px-4 py-3 rounded-xl bg-background/50 border border-border focus:ring-2 focus:ring-primary/50 outline-none transition-all placeholder:text-muted-foreground/40"
              required
            />
            <p className="text-xs text-muted-foreground mt-2 ml-1">We'll crawl this website to extract knowledge.</p>
          </div>
        )}

        {activeSource === 'database' && (
          <div className="space-y-4">
             <div>
              <label className="block text-sm font-medium mb-3 text-muted-foreground">Database Type</label>
              <div className="grid grid-cols-3 gap-3">
                <button
                  type="button"
                  onClick={() => setDbType('mongodb')}
                  className={`flex flex-col items-center justify-center p-3 rounded-xl border transition-all duration-200 ${
                    dbType === 'mongodb' 
                    ? 'bg-green-500/10 border-green-500/50 text-green-600' 
                    : 'bg-background/30 border-border hover:bg-background/50 hover:border-primary/30 text-muted-foreground'
                  }`}
                >
                  <Server className="w-6 h-6 mb-2" />
                  <span className="text-xs font-medium">MongoDB</span>
                </button>
                <button
                  type="button"
                  onClick={() => setDbType('postgresql')}
                  className={`flex flex-col items-center justify-center p-3 rounded-xl border transition-all duration-200 ${
                    dbType === 'postgresql' 
                    ? 'bg-blue-500/10 border-blue-500/50 text-blue-600' 
                    : 'bg-background/30 border-border hover:bg-background/50 hover:border-primary/30 text-muted-foreground'
                  }`}
                >
                  <Database className="w-6 h-6 mb-2" />
                  <span className="text-xs font-medium">PostgreSQL</span>
                </button>
                 <button
                  type="button"
                  onClick={() => setDbType('mysql')}
                  className={`flex flex-col items-center justify-center p-3 rounded-xl border transition-all duration-200 ${
                    dbType === 'mysql' 
                    ? 'bg-orange-500/10 border-orange-500/50 text-orange-600' 
                    : 'bg-background/30 border-border hover:bg-background/50 hover:border-primary/30 text-muted-foreground'
                  }`}
                >
                  <LayoutTemplate className="w-6 h-6 mb-2" />
                  <span className="text-xs font-medium">MySQL</span>
                </button>
              </div>
             </div>

            <div>
              <label className="block text-sm font-medium mb-2 text-muted-foreground">Connection String</label>
              <input
                type="text"
                value={connectionString}
                onChange={(e) => setConnectionString(e.target.value)}
                placeholder={getDbPlaceholder()}
                className="w-full px-4 py-3 rounded-xl bg-background/50 border border-border focus:ring-2 focus:ring-primary/50 outline-none transition-all font-mono text-sm placeholder:text-muted-foreground/40"
                required
              />
            </div>
          </div>
        )}

        {activeSource === 'pdf' && (
          <div>
            <label className="block text-sm font-medium mb-2 text-muted-foreground">Upload Document</label>
            <div className="border-2 border-dashed border-border rounded-xl p-8 text-center hover:border-primary/50 hover:bg-primary/5 transition-all cursor-pointer group">
              <input
                type="file"
                accept=".pdf,.csv,.txt"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
                className="hidden"
                id="file-upload"
              />
              <label htmlFor="file-upload" className="cursor-pointer flex flex-col items-center w-full h-full">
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

        <button
          type="submit"
          disabled={activeSource === 'website' && !url || activeSource === 'database' && !connectionString || activeSource === 'pdf' && !file}
          className="w-full py-3.5 bg-primary text-primary-foreground rounded-xl font-medium hover:opacity-90 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg shadow-primary/25 mt-4"
        >
          {activeSource === 'website' ? 'Crawl Website' : activeSource === 'database' ? 'Connect Database' : 'Upload Document'}
        </button>
      </form>
      </div>
    </div>
  );
};
