import React, { useState } from 'react';
import { History, RotateCcw, AlertCircle } from 'lucide-react';
import { useSession } from '../contexts/SessionContext';
import { Card } from '../components/common/Card';
import { Button } from '../components/common/Button';

export const Revaluation: React.FC = () => {
  const { auditHistory, undoReval, revaluateQuestion } = useSession();
  const [targetQ, setTargetQ] = useState<string>('A1');
  const [newScore, setNewScore] = useState<number>(3);
  const [reasonText, setReasonText] = useState<string>('');

  const handleRevalSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!reasonText.trim()) return;
    revaluateQuestion(targetQ, newScore, reasonText.trim());
    setReasonText('');
  };

  return (
    <div className="space-y-8 font-sans p-2">
      {/* Header */}
      <div className="flex justify-between items-end border-b border-zinc-900 pb-5">
        <div className="space-y-1.5">
          <h1 className="text-3xl font-extrabold text-white tracking-tight uppercase">Revaluation Module</h1>
          <p className="text-zinc-500 font-light text-sm">Review modifications, correct errors, and verify audit trails.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Left Side: Submit New Revaluation Form */}
        <Card className="p-6 bg-zinc-950 border border-zinc-800 space-y-4 lg:col-span-1">
          <div className="border-b border-zinc-900 pb-3">
            <h3 className="text-sm font-semibold text-white tracking-widest uppercase">Modify Grade</h3>
          </div>

          <form onSubmit={handleRevalSubmit} className="space-y-4">
            <div className="space-y-1.5">
              <label className="text-xs font-medium tracking-wider text-zinc-400 uppercase" htmlFor="target-q">
                Question Number
              </label>
              <select
                id="target-q"
                value={targetQ}
                onChange={(e) => setTargetQ(e.target.value)}
                className="w-full bg-zinc-900 border border-zinc-800 text-sm px-4 py-3 rounded-2xl outline-none focus:border-zinc-700 text-white cursor-pointer"
              >
                <option value="A1">Question A1 (Section A)</option>
                <option value="A2">Question A2 (Section A)</option>
                <option value="B1">Question B1 (Section B)</option>
                <option value="B2">Question B2 (Section B)</option>
                <option value="C1">Question C1 (Section C)</option>
              </select>
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-medium tracking-wider text-zinc-400 uppercase" htmlFor="new-score">
                New Marks
              </label>
              <input
                id="new-score"
                type="number"
                min={0}
                max={10}
                value={newScore}
                onChange={(e) => setNewScore(parseInt(e.target.value) || 0)}
                className="w-full bg-zinc-900 border border-zinc-800 text-sm px-4 py-3 rounded-2xl outline-none focus:border-zinc-700 text-white"
                required
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-medium tracking-wider text-zinc-400 uppercase" htmlFor="reason">
                Justification Reason
              </label>
              <textarea
                id="reason"
                rows={3}
                placeholder="e.g. Correct keyword matches identified on secondary review."
                value={reasonText}
                onChange={(e) => setReasonText(e.target.value)}
                className="w-full bg-zinc-900 border border-zinc-800 text-sm px-4 py-3 rounded-2xl outline-none focus:border-zinc-700 text-white resize-none"
                required
              />
            </div>

            <Button type="submit" variant="primary" className="w-full mt-2">
              Log Mark Revision
            </Button>
          </form>
        </Card>

        {/* Right Side: Audit Trail Timeline Logs */}
        <Card className="p-6 bg-zinc-950 border border-zinc-800 space-y-4 lg:col-span-2">
          <div className="flex justify-between items-center border-b border-zinc-900 pb-3">
            <h3 className="text-sm font-semibold text-white tracking-widest uppercase">System Audit Logs</h3>
            <span className="text-xs text-zinc-500 font-mono flex items-center space-x-1">
              <History className="w-3.5 h-3.5" />
              <span>{auditHistory.length} Changes Recorded</span>
            </span>
          </div>

          <div className="space-y-4 max-h-[380px] overflow-y-auto pr-1">
            {auditHistory.length === 0 ? (
              <div className="py-16 text-center space-y-3">
                <AlertCircle className="w-6 h-6 text-zinc-700 mx-auto" />
                <p className="text-xs text-zinc-650 italic">No grading changes recorded for this session.</p>
              </div>
            ) : (
              auditHistory.map((log) => (
                <div 
                  key={log.id} 
                  className="p-4 bg-zinc-900/30 border border-zinc-900 rounded-2xl flex flex-col md:flex-row md:items-center justify-between gap-4"
                >
                  <div className="space-y-1.5">
                    <div className="flex items-center space-x-2.5">
                      <span className="text-xs font-mono font-bold bg-white text-black px-2 py-0.5 rounded">
                        {log.question_no}
                      </span>
                      <span className="text-xs text-zinc-400">
                        Score modified: <strong className="text-zinc-500 line-through">{log.old_marks}</strong> &rarr; <strong className="text-white">{log.new_marks}</strong> marks
                      </span>
                    </div>
                    <p className="text-xs text-zinc-500 font-light italic">"{log.reason}"</p>
                    <span className="text-[10px] text-zinc-600 font-mono block">
                      ID: {log.register_number} &bull; Timestamp: {new Date(log.timestamp).toLocaleTimeString()}
                    </span>
                  </div>
                  
                  <Button 
                    onClick={() => undoReval(log.question_no)} 
                    variant="outline" 
                    size="sm" 
                    className="h-8 min-h-8 text-xs rounded-xl flex items-center space-x-1 px-3 self-end md:self-auto"
                  >
                    <RotateCcw className="w-3.5 h-3.5" />
                    <span>Undo</span>
                  </Button>
                </div>
              ))
            )}
          </div>
        </Card>

      </div>
    </div>
  );
};
export default Revaluation;
