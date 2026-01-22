import React from 'react';
import { Globe, FileText, Database } from 'lucide-react';

type SourceType = 'website' | 'pdf' | 'database';

interface SourceSelectorProps {
  selectedSource: SourceType;
  onSelect: (source: SourceType) => void;
}

export const SourceSelector: React.FC<SourceSelectorProps> = ({ selectedSource, onSelect }) => {
  const sources: { id: SourceType; label: string; icon: React.ReactNode }[] = [
    { id: 'website', label: 'Website', icon: <Globe className="w-4 h-4 mr-2" /> },
    { id: 'pdf', label: 'PDF / Doc', icon: <FileText className="w-4 h-4 mr-2" /> },
    { id: 'database', label: 'Database', icon: <Database className="w-4 h-4 mr-2" /> },
  ];

  return (
    <div className="flex space-x-1 p-1 bg-muted/40 rounded-xl mb-6 backdrop-blur-sm border border-border/40">
      {sources.map((source) => (
        <button
          key={source.id}
          onClick={() => onSelect(source.id)}
          className={`flex-1 flex items-center justify-center py-2.5 px-4 rounded-lg text-sm font-medium transition-all duration-300 ${
            selectedSource === source.id
              ? 'bg-background text-primary shadow-sm ring-1 ring-border/50'
              : 'text-muted-foreground hover:text-foreground hover:bg-background/40'
          }`}
        >
          {source.icon}
          {source.label}
        </button>
      ))}
    </div>
  );
};
