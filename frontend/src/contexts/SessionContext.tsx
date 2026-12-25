/**
 * contexts/SessionContext.tsx — Global Evaluation State (React Context)
 * ---------------------------------------------------------------------------
 * Status: [USED] Provider wraps the whole app in App.tsx; consumed via `useSession()`
 *         by Dashboard, VoiceContext, LiveAnnouncer, and useKeyboardShortcuts.
 * Purpose: Stores and syncs student details, answer sheets, questions, marks,
 *          answer-key comparisons, final results, revaluation history, and
 *          screen-reader announcements with the FastAPI backend.
 *
 * Unused exported functions flagged below:
 *   - [UNUSED] addMarks     (0 external uses; voice commands go via /api/text-command or /api/voice/command)
 *   - [UNUSED] reduceMarks  (0 external uses)
 *   - [UNUSED] undoReval    (0 external uses; backend action_engine also has no "undo" intent handler)
 */
import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { api } from '../services/api';
import type { Student, Question, FileData, ComparisonResult, FinalResult, RevaluationAudit } from '../types';

interface SessionContextType {
  activeFile: FileData | null;
  student: Student | null;
  questions: Question[];
  currentQuestionIndex: number; // 1-indexed
  questionMarks: Record<string, number>;
  comparison: ComparisonResult | null;
  finalResult: FinalResult | null;
  availableFiles: FileData[];
  auditHistory: RevaluationAudit[];
  attendedQuestions: { attended: string[], unattended: string[] } | null;
  loading: boolean;
  announcement: string;
  triggerAnnouncement: (msg: string) => void;
  loadFilesList: () => Promise<FileData[]>;
  openFile: (fileId: number) => Promise<void>;
  nextQuestion: () => Promise<void>;
  prevQuestion: () => Promise<void>;
  goToQuestion: (indexOrNo: number | string) => Promise<void>;
  checkAnswer: () => Promise<void>;
  assignMarks: (marks: number) => Promise<void>;
  addMarks: (marks: number) => Promise<void>;
  reduceMarks: (marks: number) => Promise<void>;
  finishGrading: () => Promise<void>;
  revaluateQuestion: (qNo: string, newMarks: number, reason: string) => Promise<void>;
  undoReval: (qNo: string) => Promise<void>;
  syncWithBackend: (data: any) => void;
}

const SessionContext = createContext<SessionContextType | undefined>(undefined);

export const SessionProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [activeFile, setActiveFile] = useState<FileData | null>(null);
  const [student, setStudent] = useState<Student | null>(null);
  const [questions, setQuestions] = useState<Question[]>([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState<number>(1);
  const [questionMarks, setQuestionMarks] = useState<Record<string, number>>({});
  const [comparison, setComparison] = useState<ComparisonResult | null>(null);
  const [finalResult, setFinalResult] = useState<FinalResult | null>(null);
  const [availableFiles, setAvailableFiles] = useState<FileData[]>([]);
  const [auditHistory, setAuditHistory] = useState<RevaluationAudit[]>([]);
  const [attendedQuestions, setAttendedQuestions] = useState<{ attended: string[], unattended: string[] } | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [announcement, setAnnouncement] = useState<string>('');

  const triggerAnnouncement = (msg: string) => {
    setAnnouncement(msg);
    setTimeout(() => setAnnouncement(''), 1000);
  };

  const loadFilesList = async (): Promise<FileData[]> => {
    try {
      const files = await api.getFiles();
      setAvailableFiles(files);
      return files;
    } catch (e) {
      console.error("Error loading files list:", e);
      return [];
    }
  };

  useEffect(() => {
    loadFilesList();
  }, []);

  const syncStateFromBackend = async (regNo: string) => {
    try {
      const evalData = await api.getEvaluation(regNo);
      if (evalData) {
        setQuestionMarks(
          evalData.questions.reduce((acc: Record<string, number>, q: any) => {
            if (q.marks !== undefined) {
              acc[q.question_no] = q.marks;
            }
            return acc;
          }, {})
        );
      }

      const attendedData = await api.getAttended(regNo);
      if (attendedData) {
        setAttendedQuestions({
          attended: attendedData.attended || [],
          unattended: attendedData.unattended || []
        });
      }

      const history = await api.getAuditHistory(regNo);
      setAuditHistory(history || []);

      const statusData = await api.getEvaluationStatus(regNo);
      if (statusData) {
        setCurrentQuestionIndex(statusData.current_question || 1);
      }
    } catch (e) {
      console.error("Error syncing states with backend:", e);
    }
  };

  const openFile = async (fileId: number) => {
    setLoading(true);
    try {
      const res = await api.openPaper(fileId);

      const matchedFile = availableFiles.find(f => f.id === fileId) || {
        id: fileId,
        name: res.current_file || 'Student Paper',
        path: ''
      };
      setActiveFile(matchedFile);

      const studentInfo: Student = {
        student_name: res.student_name,
        register_number: res.register_number,
        subject: res.subject
      };
      setStudent(studentInfo);

      const clientQs: Question[] = res.questions.map(q => ({
        index: q.index,
        question_no: q.question_no,
        section: q.section,
        question: q.question,
        answer: q.answer
      }));

      setQuestions(clientQs);
      setCurrentQuestionIndex(res.current_question || 1);
      setQuestionMarks(res.question_marks || {});
      setComparison(null);
      setFinalResult(null);

      await syncStateFromBackend(res.register_number);

      triggerAnnouncement(`Opened file ${matchedFile.name}. Recovered previous evaluations. Loaded student details: ${studentInfo.student_name}. Subject: ${studentInfo.subject}.`);
    } catch (e) {
      console.error("API openFile failed:", e);
      triggerAnnouncement("Failed to open file. Please make sure backend is running.");
      throw e;
    } finally {
      setLoading(false);
    }
  };

  const nextQuestion = async () => {
    if (!student) return;
    setLoading(true);
    try {
      await api.sendCommand("next");
      const sessionData = await api.getSession();
      syncWithBackend(sessionData);

      const status = await api.getEvaluationStatus(student.register_number);
      setCurrentQuestionIndex(status.current_question || 1);
      setComparison(null);

      const nextQ = questions[(status.current_question || 1) - 1];
      if (nextQ) {
        const currentScore = sessionData.question_marks[nextQ.question_no] || 0;
        triggerAnnouncement(`Moved to question ${nextQ.question_no}. Section ${nextQ.section}. ${nextQ.question}. Current marks assigned: ${currentScore}.`);
      }
    } catch (e) {
      console.error("nextQuestion error:", e);
    } finally {
      setLoading(false);
    }
  };

  const prevQuestion = async () => {
    if (!student) return;
    setLoading(true);
    try {
      await api.sendCommand("previous");
      const sessionData = await api.getSession();
      syncWithBackend(sessionData);

      const status = await api.getEvaluationStatus(student.register_number);
      setCurrentQuestionIndex(status.current_question || 1);
      setComparison(null);

      const prevQ = questions[(status.current_question || 1) - 1];
      if (prevQ) {
        const currentScore = sessionData.question_marks[prevQ.question_no] || 0;
        triggerAnnouncement(`Moved back to question ${prevQ.question_no}. Section ${prevQ.section}. ${prevQ.question}. Current marks assigned: ${currentScore}.`);
      }
    } catch (e) {
      console.error("prevQuestion error:", e);
    } finally {
      setLoading(false);
    }
  };

  const goToQuestion = async (indexOrNo: number | string) => {
    if (!student) return;
    let qNo = "";
    if (typeof indexOrNo === 'number') {
      if (indexOrNo < 1 || indexOrNo > questions.length) return;
      qNo = questions[indexOrNo - 1].question_no;
    } else {
      qNo = indexOrNo;
    }

    setLoading(true);
    try {
      await api.sendCommand(`question ${qNo}`);
      const sessionData = await api.getSession();
      syncWithBackend(sessionData);

      const status = await api.getEvaluationStatus(student.register_number);
      setCurrentQuestionIndex(status.current_question || 1);
      setComparison(null);

      const currentScore = sessionData.question_marks[qNo] || 0;
      triggerAnnouncement(`Moved to question ${qNo}. Current marks: ${currentScore}.`);
    } catch (e) {
      console.error("goToQuestion error:", e);
    } finally {
      setLoading(false);
    }
  };

  const checkAnswer = async () => {
    if (!student || questions.length === 0) return;
    setLoading(true);
    try {
      const activeQ = questions[currentQuestionIndex - 1];
      const res = await api.checkAnswer(student.register_number, activeQ.question_no, activeQ.answer);

      const mappedComparison: ComparisonResult = {
        question_no: res.question_no,
        student_answer: res.student_answer,
        expected_answer: res.expected_answer,
        similarity: res.similarity,
        suggestion: res.suggestion,
        suggested_marks: res.suggested_marks,
        max_marks: res.max_marks,
        section: res.section,
        skipped: res.skipped,
        matched_keywords: res.matched_keywords,
        missing_keywords: res.missing_keywords
      };

      setComparison(mappedComparison);
      triggerAnnouncement(`Question ${res.question_no}. Expected answer is: ${res.expected_answer}. Semantic similarity is ${res.similarity} percent. Suggested marks: ${res.suggested_marks}. Recommendation: ${res.suggestion}`);
    } catch (e) {
      console.error("checkAnswer error:", e);
    } finally {
      setLoading(false);
    }
  };

  const assignMarks = async (marks: number) => {
    if (!student || questions.length === 0) return;
    setLoading(true);
    try {
      const activeQ = questions[currentQuestionIndex - 1];
      const res = await api.mutateMarks(activeQ.question_no, marks, "give");
      setQuestionMarks(res.question_marks || {});

      await syncStateFromBackend(student.register_number);
      triggerAnnouncement(`Assigned ${marks} marks to question ${activeQ.question_no}.`);
    } catch (e) {
      console.error("assignMarks error:", e);
      throw e;
    } finally {
      setLoading(false);
    }
  };

  // [UNUSED] Not called by any UI component (voice commands handle add marks on the backend)
  const addMarks = async (marks: number) => {
    if (!student || questions.length === 0) return;
    setLoading(true);
    try {
      const activeQ = questions[currentQuestionIndex - 1];
      const res = await api.mutateMarks(activeQ.question_no, marks, "add");
      setQuestionMarks(res.question_marks || {});

      await syncStateFromBackend(student.register_number);
      triggerAnnouncement(`Added ${marks} marks to question ${activeQ.question_no}.`);
    } catch (e) {
      console.error("addMarks error:", e);
      throw e;
    } finally {
      setLoading(false);
    }
  };

  // [UNUSED] Not called by any UI component (voice commands handle reduce marks on the backend)
  const reduceMarks = async (marks: number) => {
    if (!student || questions.length === 0) return;
    setLoading(true);
    try {
      const activeQ = questions[currentQuestionIndex - 1];
      const res = await api.mutateMarks(activeQ.question_no, marks, "reduce");
      setQuestionMarks(res.question_marks || {});

      await syncStateFromBackend(student.register_number);
      triggerAnnouncement(`Reduced question ${activeQ.question_no} marks by ${marks}.`);
    } catch (e) {
      console.error("reduceMarks error:", e);
      throw e;
    } finally {
      setLoading(false);
    }
  };

  const finishGrading = async () => {
    if (!student) return;
    setLoading(true);
    try {
      await api.getResults();
      const finalResultData = await api.getResult(student.register_number);

      const mappedResult: FinalResult = {
        section_a_total: finalResultData.section_a_total,
        section_a_max: finalResultData.section_a_max,
        section_a_best_used: finalResultData.section_a_best_used || [],
        section_b_total: finalResultData.section_b_total,
        section_b_max: finalResultData.section_b_max,
        section_b_best_used: finalResultData.section_b_best_used || [],
        section_c_total: finalResultData.section_c_total,
        section_c_max: finalResultData.section_c_max,
        section_c_best_used: finalResultData.section_c_best_used || [],
        total_marks: finalResultData.total_marks,
        max_marks: finalResultData.max_marks,
        percentage: finalResultData.percentage,
        grade: finalResultData.grade,
        grade_description: finalResultData.grade_description
      };

      setFinalResult(mappedResult);
      triggerAnnouncement(`Evaluation completed. Section A: ${mappedResult.section_a_total} marks. Section B: ${mappedResult.section_b_total} marks. Section C: ${mappedResult.section_c_total} marks. Total final score is ${mappedResult.total_marks} out of ${mappedResult.max_marks}. Final Grade is ${mappedResult.grade} (${mappedResult.grade_description}).`);
    } catch (e) {
      console.error("finishGrading error:", e);
      throw e;
    } finally {
      setLoading(false);
    }
  };

  const revaluateQuestion = async (qNo: string, newMarks: number, reason: string) => {
    if (!student) return;
    setLoading(true);
    try {
      await api.updateRevaluation(student.register_number, qNo, newMarks, reason);
      const res = await api.getSession();
      setQuestionMarks(res.question_marks || {});

      await syncStateFromBackend(student.register_number);
      triggerAnnouncement(`Revaluation audit saved. Question ${qNo} updated to ${newMarks} marks.`);
    } catch (e) {
      console.error("revaluateQuestion error:", e);
      throw e;
    } finally {
      setLoading(false);
    }
  };

  // [UNUSED] Not called by any UI component (and backend has no "undo" intent handler)
  const undoReval = async (qNo: string) => {
    if (!student) return;
    setLoading(true);
    try {
      await api.sendCommand(`undo ${qNo}`);
      await syncStateFromBackend(student.register_number);
      triggerAnnouncement(`Reverted Question ${qNo}.`);
    } catch (e) {
      console.error("undoReval error:", e);
    } finally {
      setLoading(false);
    }
  };

  const syncWithBackend = useCallback((data: any) => {
    if (!data) return;
    if (data.student_name) {
      setStudent({
        student_name: data.student_name,
        register_number: data.register_number,
        subject: data.subject
      });
    }
    if (data.evaluation_finished && data.register_number) {
      api.getResult(data.register_number).then(res => {
        setFinalResult({
          section_a_total: res.section_a_total,
          section_a_max: res.section_a_max,
          section_a_best_used: res.section_a_best_used || [],
          section_b_total: res.section_b_total,
          section_b_max: res.section_b_max,
          section_b_best_used: res.section_b_best_used || [],
          section_c_total: res.section_c_total,
          section_c_max: res.section_c_max,
          section_c_best_used: res.section_c_best_used || [],
          total_marks: res.total_marks,
          max_marks: res.max_marks,
          percentage: res.percentage,
          grade: res.grade,
          grade_description: res.grade_description
        });
      }).catch(err => {
        console.error("Error fetching result during sync:", err);
      });
    } else {
      setFinalResult(null);
    }
    if (data.questions && data.questions.length > 0) {
      setQuestions(data.questions.map((q: any) => ({
        index: q.index,
        question_no: q.question_no,
        section: q.section,
        question: q.question,
        answer: q.answer
      })));
    }
    if (data.current_question) {
      setCurrentQuestionIndex(data.current_question);
    }
    if (data.question_marks) {
      setQuestionMarks(data.question_marks);
    }
    if (data.current_file && availableFiles.length > 0) {
      const match = availableFiles.find(f => f.name === data.current_file || f.path.endsWith(data.current_file));
      if (match) setActiveFile(match);
    }
    if (data.attended !== undefined && data.unattended !== undefined) {
      setAttendedQuestions({
        attended: data.attended || [],
        unattended: data.unattended || []
      });
    }
    if (data.audit_history !== undefined) {
      setAuditHistory(data.audit_history || []);
    }
    if (data.last_answer_check && data.last_answer_check.question_no && data.last_answer_check.student_answer !== "Check answer first for detailed comparison.") {
      const activeQ = data.questions ? data.questions[data.current_question - 1] : null;
      const activeQNo = activeQ ? activeQ.question_no : null;
      if (!activeQNo || data.last_answer_check.question_no === activeQNo) {
        setComparison({
          question_no: data.last_answer_check.question_no,
          student_answer: data.last_answer_check.student_answer,
          expected_answer: data.last_answer_check.expected_answer,
          similarity: data.last_answer_check.similarity,
          suggestion: data.last_answer_check.suggestion,
          suggested_marks: data.last_answer_check.suggested_marks,
          max_marks: data.last_answer_check.max_marks,
          section: data.last_answer_check.section,
          skipped: data.last_answer_check.skipped,
          matched_keywords: data.last_answer_check.matched_keywords,
          missing_keywords: data.last_answer_check.missing_keywords
        });
      } else {
        setComparison(null);
      }
    } else {
      setComparison(null);
    }
  }, [availableFiles]);

  return (
    <SessionContext.Provider value={{
      activeFile,
      student,
      questions,
      currentQuestionIndex,
      questionMarks,
      comparison,
      finalResult,
      availableFiles,
      auditHistory,
      attendedQuestions,
      loading,
      announcement,
      triggerAnnouncement,
      loadFilesList,
      openFile,
      nextQuestion,
      prevQuestion,
      goToQuestion,
      checkAnswer,
      assignMarks,
      addMarks,
      reduceMarks,
      finishGrading,
      revaluateQuestion,
      undoReval,
      syncWithBackend
    }}>
      {children}
    </SessionContext.Provider>
  );
};

export const useSession = () => {
  const context = useContext(SessionContext);
  if (context === undefined) {
    throw new Error('useSession must be used within a SessionProvider');
  }
  return context;
};
