export interface Student {
  id?: number;
  student_name: string;
  register_number: string;
  subject: string;
}

export interface Question {
  index: number;
  question_no: string;
  section: string;
  question: string;
  answer: string;
}

export interface Evaluation {
  id?: number;
  register_number: string;
  question_no: string;
  section: string;
  marks: number;
}

export interface SessionState {
  id?: number;
  register_number: string;
  current_question: number;
  total_marks: number;
}

export interface RevaluationAudit {
  id: number;
  register_number: string;
  question_no: string;
  old_marks: number;
  new_marks: number;
  reason: string;
  similarity: number;
  timestamp: string;
}

export interface FinalResult {
  section_a_total: number;
  section_a_max: number;
  section_a_best_used: number[];
  section_b_total: number;
  section_b_max: number;
  section_b_best_used: number[];
  section_c_total: number;
  section_c_max: number;
  section_c_best_used: number[];
  total_marks: number;
  max_marks: number;
  percentage: number;
  grade: string;
  grade_description: string;
}

export interface FileData {
  id: number;
  name: string;
  path: string;
}

export interface ComparisonResult {
  question_no: string;
  student_answer: string;
  expected_answer: string;
  similarity: number;
  suggestion: string;
  suggested_marks: number;
  max_marks: number;
  section: string;
  skipped: boolean;
  matched_keywords?: string[];
  missing_keywords?: string[];
  error?: boolean;
  message?: string;
}
