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
    <div className="flex space-x-2 mb-6 p-1 bg-muted/50 rounded-lg backdrop-blur-sm border border-border/50">
      {sources.map((source) => (
        <button
          key={source.id}
          onClick={() => onSelect(source.id)}
          className={`flex-1 flex items-center justify-center py-2 px-4 rounded-md text-sm font-medium transition-all duration-200 ${
            selectedSource === source.id
              ? 'bg-background text-foreground shadow-xs'
              : 'text-muted-foreground hover:text-foreground hover:bg-background/50'
          }`}
        >
          {source.icon}
          {source.label}
        </button>
      ))}
    </div>
  );
};
