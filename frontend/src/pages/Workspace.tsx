import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, ArrowRight, Play, CheckCircle2, HelpCircle } from 'lucide-react';
import { useSession } from '../contexts/SessionContext';
import { Card } from '../components/common/Card';
import { Button } from '../components/common/Button';

export const Workspace: React.FC = () => {
  const navigate = useNavigate();
  const {
    activeFile,
    student,
    questions,
    currentQuestionIndex,
    questionMarks,
    comparison,
    loading,
    nextQuestion,
    prevQuestion,
    goToQuestion,
    checkAnswer,
    assignMarks,
    addMarks,
    reduceMarks,
    finishGrading
  } = useSession();

  if (!activeFile) {
    return (
      <div className="min-h-[70vh] flex flex-col items-center justify-center text-center space-y-6 font-sans">
        <div className="w-16 h-16 rounded-full border border-dashed border-zinc-800 flex items-center justify-center">
          <Play className="w-6 h-6 text-zinc-500 fill-zinc-500" />
        </div>
        <div className="space-y-1">
          <h2 className="text-lg font-bold text-white tracking-widest uppercase">No Active Evaluation Session</h2>
          <p className="text-zinc-500 font-light text-sm max-w-md leading-relaxed">
            Please select a student document first to extract details and activate the workspace.
          </p>
        </div>
        <Button onClick={() => navigate('/browser')} variant="primary">
          Select Student Paper
        </Button>
      </div>
    );
  }

  const activeQ = questions[currentQuestionIndex - 1];
  const maxMarks = activeQ?.section === "A" ? 3 : (activeQ?.section === "B" ? 5 : 10);
  const currentAssignedScore = questionMarks[activeQ?.question_no] || 0;

  const handleFinish = async () => {
    await finishGrading();
    navigate('/results');
  };

  return (
    <div className="space-y-6 font-sans p-1">

      {/* Student Details Header */}
      <Card className="p-6 bg-zinc-950 border border-zinc-800 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="space-y-1">
          <span className="text-[10px] font-mono tracking-widest text-zinc-500 uppercase"> MCA Grading Module &bull; {student?.subject}</span>
          <h2 className="text-xl font-bold text-white tracking-tight">{student?.student_name}</h2>
          <p className="text-xs text-zinc-500 font-mono">Reg ID: {student?.register_number} &bull; File: {activeFile.name}</p>
        </div>

        {/* Progress tracker */}
        <div className="flex items-center space-x-6">
          <div className="text-right">
            <span className="text-[10px] font-mono tracking-widest text-zinc-500 uppercase block">Progress</span>
            <span className="text-sm font-semibold text-white">{currentQuestionIndex} of {questions.length} Questions</span>
          </div>
          <div className="w-32 bg-zinc-900 h-2.5 rounded-full overflow-hidden border border-zinc-800/80">
            <div
              className="bg-white h-full transition-all duration-300"
              style={{ width: `${(currentQuestionIndex / questions.length) * 100}%` }}
            />
          </div>
        </div>
      </Card>

      {/* Timeline Navigator */}
      <div className="flex items-center space-x-1 overflow-x-auto pb-2 border-b border-zinc-900">
        {questions.map((q) => {
          const isSelected = q.index === currentQuestionIndex;
          const hasScore = questionMarks[q.question_no] !== undefined;

          return (
            <button
              key={q.question_no}
              onClick={() => goToQuestion(q.index)}
              className={`
                min-w-[50px] py-2.5 px-3.5 rounded-xl border text-xs font-mono font-medium transition-all cursor-pointer focus-ring
                ${isSelected
                  ? 'bg-white text-black border-transparent shadow'
                  : hasScore
                    ? 'bg-zinc-900 text-zinc-300 border-zinc-850 hover:border-zinc-700'
                    : 'bg-zinc-950 text-zinc-650 border-zinc-900 hover:border-zinc-800'
                }
              `}
              aria-label={`Go to Question ${q.question_no}`}
            >
              {q.question_no}
            </button>
          );
        })}
      </div>

      {/* Main Split Panels */}
      {activeQ && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">

          {/* Left Panel: Student response viewer */}
          <Card className="p-6 bg-zinc-950 border border-zinc-850/80 space-y-6 flex flex-col justify-between min-h-[460px]">
            <div className="space-y-4">
              <div className="flex justify-between items-center border-b border-zinc-900 pb-3">
                <span className="text-xs font-mono tracking-widest text-zinc-500 uppercase">Question {activeQ.question_no} &bull; Section {activeQ.section}</span>
                <span className="text-[11px] font-mono bg-zinc-900 text-zinc-400 px-2 py-0.5 rounded border border-zinc-800">Max {maxMarks} Marks</span>
              </div>
              <h3 className="text-base font-semibold text-white tracking-tight leading-relaxed">{activeQ.question}</h3>

              <div className="h-px bg-zinc-900/60" />

              <div className="space-y-2">
                <span className="text-xs font-mono tracking-widest text-zinc-500 uppercase block">Student Written Answer</span>
                <div className="bg-zinc-900/30 border border-zinc-900/80 p-5 rounded-2xl max-h-60 overflow-y-auto">
                  <p className="text-[15px] font-light leading-relaxed text-zinc-300 whitespace-pre-wrap">{activeQ.answer}</p>
                </div>
              </div>
            </div>

            {/* Navigation buttons */}
            <div className="flex items-center justify-between border-t border-zinc-900 pt-5">
              <Button onClick={prevQuestion} variant="outline" size="sm" className="flex items-center space-x-2" disabled={currentQuestionIndex === 1}>
                <ArrowLeft className="w-4 h-4" />
                <span>Previous</span>
              </Button>
              <Button onClick={nextQuestion} variant="outline" size="sm" className="flex items-center space-x-2" disabled={currentQuestionIndex === questions.length}>
                <span>Next</span>
                <ArrowRight className="w-4 h-4" />
              </Button>
            </div>
          </Card>

          {/* Right Panel: Grading guidance & evaluation */}
          <Card className="p-6 bg-zinc-950 border border-zinc-850/80 space-y-6 flex flex-col justify-between min-h-[460px]">
            <div className="space-y-5">
              <div className="flex justify-between items-center border-b border-zinc-900 pb-3">
                <span className="text-xs font-mono tracking-widest text-zinc-500 uppercase">AI Evaluation Helper</span>
                <Button
                  onClick={checkAnswer}
                  variant="outline"
                  size="sm"
                  className="h-8 min-h-8 text-xs rounded-xl"
                  disabled={loading}
                >
                  <span>Compare Answer Key</span>
                </Button>
              </div>

              {/* Display analysis results if comparisons were triggered */}
              {comparison ? (
                <div className="space-y-4">
                  {/* Similarity metric */}
                  <div className="flex items-center justify-between bg-zinc-900/40 border border-zinc-900 p-4 rounded-2xl">
                    <div className="space-y-1">
                      <span className="text-xs font-mono tracking-widest text-zinc-500 uppercase block">Semantic Similarity</span>
                      <p className="text-xs text-zinc-400 font-light leading-relaxed">{comparison.suggestion}</p>
                    </div>
                    <div className="text-right">
                      <span className="text-3xl font-bold tracking-tight text-white font-mono">{comparison.similarity}%</span>
                    </div>
                  </div>

                  {/* Keywords indicators */}
                  <div className="space-y-2">
                    <span className="text-xs font-mono tracking-widest text-zinc-500 uppercase block">Matched Keywords</span>
                    <div className="flex flex-wrap gap-1.5">
                      {comparison.matched_keywords?.map(kw => (
                        <span key={kw} className="text-[11px] font-sans bg-zinc-900 text-zinc-300 border border-zinc-800 px-2.5 py-1 rounded-xl">
                          {kw}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="space-y-2">
                    <span className="text-xs font-mono tracking-widest text-zinc-500 uppercase block">Missing Concepts</span>
                    <div className="flex flex-wrap gap-1.5">
                      {comparison.missing_keywords?.map(kw => (
                        <span key={kw} className="text-[11px] font-sans border border-dashed border-zinc-800 text-zinc-650 px-2.5 py-1 rounded-xl">
                          {kw}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              ) : (
                <div className="p-8 flex flex-col items-center justify-center text-center space-y-3 bg-zinc-900/10 border border-dashed border-zinc-900 rounded-2xl">
                  <HelpCircle className="w-5 h-5 text-zinc-600" />
                  <div className="space-y-1">
                    <span className="text-xs font-semibold text-zinc-300">No active comparison data</span>
                    <p className="text-[11px] text-zinc-600 font-light max-w-[200px]">Click key compare to run evaluation checks.</p>
                  </div>
                </div>
              )}
            </div>

            {/* Score Inputs & Action Validators */}
            <div className="border-t border-zinc-900 pt-5 space-y-4">
              <div className="flex justify-between items-center">
                <div className="space-y-0.5">
                  <span className="text-xs font-mono tracking-widest text-zinc-500 uppercase block">Assigned Marks</span>
                  <span className="text-xs text-zinc-600">Enter marks up to limit of {maxMarks}</span>
                </div>
                <div className="flex items-center space-x-2">
                  <input
                    type="number"
                    max={maxMarks}
                    min={0}
                    value={currentAssignedScore}
                    onChange={(e) => assignMarks(Math.min(maxMarks, Math.max(0, parseInt(e.target.value) || 0)))}
                    className="w-16 bg-zinc-900 border border-zinc-800 text-center font-mono font-bold text-lg py-2 rounded-2xl outline-none focus:border-zinc-700 text-white"
                    aria-label={`Assigned marks for Question ${activeQ.question_no}`}
                  />
                  <span className="text-zinc-500 font-mono">/ {maxMarks}</span>
                </div>
              </div>

              {/* Quick increment buttons */}
              <div className="grid grid-cols-3 gap-2">
                <Button onClick={() => addMarks(1)} variant="outline" className="text-xs py-2 min-h-0 h-9 rounded-xl">
                  +1 Mark
                </Button>
                <Button onClick={() => reduceMarks(1)} variant="outline" className="text-xs py-2 min-h-0 h-9 rounded-xl">
                  -1 Mark
                </Button>
                <Button onClick={() => assignMarks(maxMarks)} variant="secondary" className="text-xs py-2 min-h-0 h-9 rounded-xl">
                  Max Marks
                </Button>
              </div>

              {/* Complete Action link */}
              {currentQuestionIndex === questions.length ? (
                <Button
                  onClick={handleFinish}
                  variant="primary"
                  className="w-full flex items-center justify-center space-x-2 mt-2"
                >
                  <CheckCircle2 className="w-4 h-4 text-black" />
                  <span>Finish & Calculate Results</span>
                </Button>
              ) : null}
            </div>

          </Card>
        </div>
      )}

    </div>
  );
};
export default Workspace;
