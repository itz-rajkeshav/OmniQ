import React from 'react';
import { Globe, FileText, Database, Trash2, CheckCircle, AlertCircle, Clock } from 'lucide-react';

interface Source {
  id: string;
  type: 'website' | 'pdf' | 'database';
  name: string;
  status: 'active' | 'processing' | 'error';
  date: string;
}

interface SourceListProps {
  sources: Source[];
  onDelete: (id: string) => void;
}

export const SourceList: React.FC<SourceListProps> = ({ sources, onDelete }) => {
  const getIcon = (type: string) => {
    switch (type) {
      case 'website': return <Globe className="w-5 h-5 text-blue-500" />;
      case 'pdf': return <FileText className="w-5 h-5 text-orange-500" />;
      case 'database': return <Database className="w-5 h-5 text-purple-500" />;
      default: return <FileText className="w-5 h-5" />;
    }
  };

  const getStatusIcon = (status: string) => {
      switch (status) {
          case 'active': return <CheckCircle className="w-3.5 h-3.5 text-green-500 mr-1.5" />;
          case 'processing': return <Clock className="w-3.5 h-3.5 text-yellow-500 mr-1.5" />;
          case 'error': return <AlertCircle className="w-3.5 h-3.5 text-red-500 mr-1.5" />;
          default: return null;
      }
  };

  return (
    <div className="backdrop-blur-md bg-card/40 border border-border/50 rounded-2xl p-6 shadow-sm h-full flex flex-col">
      <div className="flex items-center justify-between mb-6">
          <h3 className="text-xl font-semibold text-foreground/90">Your Sources</h3>
          <span className="text-xs font-medium px-2.5 py-1 rounded-full bg-primary/10 text-primary">{sources.length} Active</span>
      </div>
      
      {sources.length === 0 ? (
        <div className="flex-1 flex flex-col items-center justify-center text-muted-foreground border-2 border-dashed border-border/50 rounded-xl p-8 bg-background/30">
          <div className="p-4 rounded-full bg-muted/50 mb-4">
            <Database className="w-8 h-8 text-muted-foreground/50" />
          </div>
          <p className="font-medium text-foreground/80 mb-1">No sources added yet</p>
          <p className="text-sm text-center max-w-[200px]">Add a website, PDF, or database to start building your knowledge base.</p>
        </div>
      ) : (
        <div className="space-y-3 overflow-y-auto pr-2 custom-scrollbar flex-1 -mr-2">
          {sources.map((source) => (
            <div 
              key={source.id} 
              className="group flex items-center justify-between p-4 rounded-xl bg-background/60 border border-border/50 hover:bg-background/80 hover:border-primary/20 hover:shadow-xs transition-all duration-300"
            >
              <div className="flex items-center space-x-4 overflow-hidden">
                <div className="p-2.5 rounded-lg bg-background shadow-xs shrink-0">
                  {getIcon(source.type)}
                </div>
                <div className="min-w-0">
                  <p className="font-medium truncate text-sm text-foreground/90 mb-1">{source.name}</p>
                  <div className="flex items-center text-xs text-muted-foreground">
                    {getStatusIcon(source.status)}
                    <span className="capitalize">{source.status}</span>
                    <span className="mx-2 text-border">•</span>
                    <span>{source.date}</span>
                  </div>
                </div>
              </div>
              <button 
                onClick={() => onDelete(source.id)}
                className="p-2 text-muted-foreground/50 hover:text-destructive hover:bg-destructive/10 rounded-lg transition-all opacity-0 group-hover:opacity-100"
                title="Delete source"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
