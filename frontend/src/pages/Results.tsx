import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Award, Printer } from 'lucide-react';
import { useSession } from '../contexts/SessionContext';
import { Card } from '../components/common/Card';
import { Button } from '../components/common/Button';
import { api } from '../services/api';

export const Results: React.FC = () => {
  const navigate = useNavigate();
  const { finalResult, student } = useSession();

  // If no final result is calculated yet, show a clean helper state
  if (!finalResult) {
    return (
      <div className="min-h-[70vh] flex flex-col items-center justify-center text-center space-y-6 font-sans">
        <div className="w-16 h-16 rounded-full border border-dashed border-zinc-800 flex items-center justify-center">
          <Award className="w-6 h-6 text-zinc-500" />
        </div>
        <div className="space-y-1">
          <h2 className="text-lg font-bold text-white tracking-widest uppercase">No Final Score Generated</h2>
          <p className="text-zinc-500 font-light text-sm max-w-md leading-relaxed">
            Final results are calculated once you complete evaluations and close the active session.
          </p>
        </div>
        <Button onClick={() => navigate('/workspace')} variant="primary">
          Open Workspace
        </Button>
      </div>
    );
  }

  //  Use REAL data from API
  const sections = [
    {
      name: "Section A",
      score: finalResult?.section_a_total || 0,
      max: finalResult?.section_a_max || 15,
      rule: "Best 5 of 7 (3M each)",
      details: `${finalResult?.section_a_best_used?.length || 0} questions evaluated`
    },
    {
      name: "Section B",
      score: finalResult?.section_b_total || 0,
      max: finalResult?.section_b_max || 25,
      rule: "Best 5 of 7 (5M each)",
      details: `${finalResult?.section_b_best_used?.length || 0} questions evaluated`
    },
    {
      name: "Section C",
      score: finalResult?.section_c_total || 0,
      max: finalResult?.section_c_max || 20,
      rule: "Best 2 of 3 (10M each)",
      details: `${finalResult?.section_c_best_used?.length || 0} questions evaluated`
    },
  ];

  return (
    <div className="space-y-8 font-sans p-2">
      {/* Header */}
      <div className="flex justify-between items-end border-b border-zinc-900 pb-5">
        <div className="space-y-1.5">
          <h1 className="text-3xl font-extrabold text-white tracking-tight uppercase">Results Summary</h1>
          <p className="text-zinc-500 font-light text-sm">Calculated best-of-N grades and totals for student {student?.student_name}.</p>
        </div>
        <div className="flex items-center space-x-3">
          <Button
            onClick={() => {
              if (student?.register_number) {
                api.exportPDF(student.register_number);
              } else {
                alert("No active session to export.");
              }
            }}
            variant="outline"
            className="flex items-center space-x-2"
            aria-label="Export PDF"
          >
            <Printer className="w-4 h-4 text-white" />
            <span>Export PDF</span>
          </Button>
          <Button
            onClick={() => {
              if (student?.register_number) {
                api.exportExcel(student.register_number);
              } else {
                alert("No active session to export.");
              }
            }}
            variant="outline"
            className="flex items-center space-x-2"
            aria-label="Export Excel"
          >
            <span>Export Excel</span>
          </Button>
          <Button onClick={() => navigate('/dashboard')} variant="primary" className="flex items-center space-x-2">
            <span>Back to Dashboard</span>
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">

        {/* Left Side: Score Summary Circular Metres */}
        <Card className="p-8 bg-zinc-950 border border-zinc-800 flex flex-col items-center justify-center text-center space-y-6 lg:col-span-1">
          <span className="text-[10px] font-mono tracking-widest text-zinc-500 uppercase">Evaluation Grade</span>

          {/* Big Grade text circle */}
          <div className="w-44 h-44 rounded-full border-4 border-white/20 flex flex-col items-center justify-center relative">
            <span className="text-7xl font-bold tracking-tight text-white">{finalResult.grade}</span>
            <span className="text-xs text-zinc-500 font-light font-mono mt-1">{finalResult.percentage}%</span>
            {/* Outer accent dotted ring */}
            <div className="absolute -inset-2.5 border border-dashed border-white/5 rounded-full" />
          </div>

          <div className="space-y-1.5">
            <h3 className="text-lg font-bold text-white tracking-wider uppercase">
              {finalResult.grade_description}
            </h3>
            <p className="text-xs text-zinc-500 font-light leading-relaxed">
              Student secured {finalResult.total_marks} out of {finalResult.max_marks} marks under Best-of-N parameters.
            </p>
          </div>
        </Card>

        {/* Right Side: Section Score Details */}
        <div className="lg:col-span-2 space-y-6">
          {sections.map((section, idx) => (
            <Card key={idx} className="p-6 bg-zinc-950 border border-zinc-800 space-y-4">
              <div className="flex justify-between items-start">
                <div className="space-y-1">
                  <span className="text-xs font-mono tracking-widest text-zinc-500 uppercase">{section.name} &bull; {section.rule}</span>
                  <h4 className="text-base font-semibold text-white tracking-tight">{section.details}</h4>
                </div>
                <div className="text-right">
                  <span className="text-2xl font-bold text-white font-mono">{section.score}</span>
                  <span className="text-xs text-zinc-500 font-mono"> / {section.max}</span>
                </div>
              </div>

              {/* Progress visual */}
              <div className="w-full bg-zinc-900 h-2 rounded-full overflow-hidden border border-zinc-850">
                <div
                  className="bg-white h-full transition-all duration-300"
                  style={{ width: `${(section.score / section.max) * 100}%` }}
                />
              </div>
            </Card>
          ))}
        </div>

      </div>
    </div>
  );
};
export default Results;
