import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, Grid, List, File, ArrowUpRight, FolderOpen, RefreshCw } from 'lucide-react';
import { useSession } from '../contexts/SessionContext';
import { Card } from '../components/common/Card';
import { Button } from '../components/common/Button';

export const FileBrowser: React.FC = () => {
  const navigate = useNavigate();
  const { availableFiles, openFile, loadFilesList, loading } = useSession();
  const [searchTerm, setSearchTerm] = useState<string>('');
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('list');

  const filteredFiles = availableFiles.filter(f =>
    f.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    f.path.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleFileOpen = async (id: number) => {
    await openFile(id);
    navigate('/workspace');
  };

  return (
    <div className="space-y-8 font-sans p-2">
      {/* Page Header */}
      <div className="flex justify-between items-end border-b border-zinc-900 pb-5">
        <div className="space-y-1.5">
          <h1 className="text-3xl font-extrabold text-white tracking-tight uppercase">File Browser</h1>
          <p className="text-zinc-500 font-light text-sm">Select student answer papers to evaluate or inspect.</p>
        </div>
        <Button
          onClick={loadFilesList}
          variant="outline"
          className="flex items-center space-x-2"
          disabled={loading}
        >
          <RefreshCw className={`w-4 h-4 text-white ${loading ? 'animate-spin' : ''}`} />
          <span>Scan Directory</span>
        </Button>
      </div>

      {/* Filters & Control bar */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">

        {/* Search */}
        <div className="relative w-full md:max-w-md">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-zinc-500" />
          <input
            type="text"
            placeholder="Search by student name or register ID..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full bg-zinc-950 border border-zinc-800 text-sm pl-12 pr-4 py-3 rounded-2xl outline-none focus:border-zinc-700 text-white"
            aria-label="Search student paper list"
          />
        </div>

        {/* View mode toggle */}
        <div className="flex items-center space-x-2 self-end md:self-auto">
          <button
            onClick={() => setViewMode('grid')}
            className={`p-2.5 rounded-xl border transition-colors cursor-pointer focus-ring ${viewMode === 'grid' ? 'bg-zinc-900 border-zinc-800 text-white' : 'text-zinc-500 border-transparent hover:text-zinc-300'}`}
            aria-label="Switch to Grid View"
          >
            <Grid className="w-4 h-4" />
          </button>
          <button
            onClick={() => setViewMode('list')}
            className={`p-2.5 rounded-xl border transition-colors cursor-pointer focus-ring ${viewMode === 'list' ? 'bg-zinc-900 border-zinc-800 text-white' : 'text-zinc-500 border-transparent hover:text-zinc-300'}`}
            aria-label="Switch to List View"
          >
            <List className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Files Display Container */}
      {filteredFiles.length === 0 ? (
        <Card className="p-16 flex flex-col items-center justify-center text-center space-y-4 border border-zinc-900 bg-zinc-950/20">
          <div className="w-12 h-12 rounded-2xl border border-dashed border-zinc-800 flex items-center justify-center text-zinc-600">
            <File className="w-5 h-5" />
          </div>
          <div className="space-y-1">
            <h3 className="text-sm font-semibold text-zinc-300">No student files found</h3>
            <p className="text-xs text-zinc-600 font-light">Try scanning the answer sheets folder or verify paths.</p>
          </div>
        </Card>
      ) : viewMode === 'grid' ? (

        /* Grid Layout */
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {filteredFiles.map((file) => (
            <Card
              key={file.id}
              className="p-6 bg-zinc-950 border border-zinc-800 flex flex-col justify-between h-48 hover:border-zinc-700/80 transition-all cursor-pointer"
              onClick={() => handleFileOpen(file.id)}
            >
              <div className="flex justify-between items-start">
                <div className="p-2 bg-zinc-900 rounded-xl border border-zinc-800/80">
                  <FolderOpen className="w-5 h-5 text-white" />
                </div>
                <span className="text-[10px] font-mono text-zinc-600">Index {file.id}</span>
              </div>
              <div className="mt-4 space-y-1 flex-1">
                <h4 className="text-sm font-semibold text-zinc-200 line-clamp-1">{file.name}</h4>
                <p className="text-xs text-zinc-500 truncate font-mono">{file.path}</p>
              </div>
              <div className="flex justify-end pt-4 border-t border-zinc-900/60">
                <span className="text-[11px] font-medium tracking-wider text-white uppercase inline-flex items-center space-x-1 hover:underline">
                  <span>Open Paper</span>
                  <ArrowUpRight className="w-3 h-3" />
                </span>
              </div>
            </Card>
          ))}
        </div>
      ) : (

        /* List Layout */
        <Card className="bg-zinc-950 border border-zinc-800 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-zinc-900 text-xs font-mono tracking-widest text-zinc-500 uppercase bg-zinc-950/80">
                  <th className="py-4 px-6 font-medium">Index</th>
                  <th className="py-4 px-6 font-medium">Student / Paper Details</th>
                  <th className="py-4 px-6 font-medium">Extension Path</th>
                  <th className="py-4 px-6 font-medium text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-900/50">
                {filteredFiles.map((file) => (
                  <tr
                    key={file.id}
                    className="hover:bg-zinc-900/20 transition-colors group cursor-pointer"
                    onClick={() => handleFileOpen(file.id)}
                  >
                    <td className="py-4.5 px-6 text-sm font-mono text-zinc-400">{file.id}</td>
                    <td className="py-4.5 px-6 font-sans">
                      <span className="text-sm font-semibold text-zinc-200 group-hover:text-white transition-colors block">
                        {file.name}
                      </span>
                    </td>
                    <td className="py-4.5 px-6 text-xs text-zinc-500 font-mono">{file.path}</td>
                    <td className="py-4.5 px-6 text-right">
                      <button
                        className="text-xs text-white group-hover:underline inline-flex items-center space-x-1.5 focus-ring cursor-pointer px-3 py-1.5 bg-zinc-900 border border-zinc-850 rounded-xl"
                        aria-label={`Open grading sheet for ${file.name}`}
                      >
                        <span>Open Sheet</span>
                        <ArrowUpRight className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}
    </div>
  );
};
export default FileBrowser;
