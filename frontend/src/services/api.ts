/**
 * services/api.ts — Backend REST API Client (Axios)
 * ---------------------------------------------------------------------------
 * Status: [USED] Imported by SessionContext, VoiceContext, Dashboard, and WelcomeBanner.
 * Purpose: Single place holding every HTTP call to the FastAPI backend
 *          (`VITE_API_BASE_URL`, defaulting to http://127.0.0.1:8000).
 *
 * Unused methods flagged below:
 *   - [UNUSED] api.checkStatus      (0 external uses)
 *   - [UNUSED] api.revaluateMarks   (0 external uses; UI uses api.updateRevaluation instead)
 */
import axios from 'axios';
import type { FileData, FinalResult, RevaluationAudit } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

const client = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface ApiResponseSession {
  register_number: string;
  student_name: string;
  subject: string;
  current_file: string | null;
  current_question: number;
  current_marks: number;
  total_marks: number;
  best_n_total: number;
  evaluation_started: boolean;
  evaluation_finished: boolean;
  questions: Array<{
    index: number;
    question_no: string;
    section: string;
    question: string;
    answer: string;
  }>;
  question_marks: Record<string, number>;
}

export const api = {
  // [UNUSED] Health check helper (not called anywhere in the UI currently)
  checkStatus: async (): Promise<boolean> => {
    try {
      const res = await client.get('/api/health');
      return res.status === 200;
    } catch {
      return false;
    }
  },

  sendCommand: async (command: string): Promise<any> => {
    const res = await client.post<any>('/api/text-command', { command });
    return res.data;
  },

  // Upload voice command blob from browser
  uploadVoiceCommand: async (audioBlob: Blob): Promise<any> => {
    const formData = new FormData();
    formData.append('audio', audioBlob, 'command.webm');
    const res = await client.post('/api/voice/command', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return res.data;
  },

  // Fetch list of files
  getFiles: async (): Promise<FileData[]> => {
    const res = await client.get<any>('/api/files');

    // Handle the actual API response format
    if (res.data && res.data.files && Array.isArray(res.data.files)) {
      return res.data.files.map((file: any, index: number) => ({
        id: index + 1,
        name: file.filename || file.name || `File ${index + 1}`,
        path: file.path || ''
      }));
    }

    if (Array.isArray(res.data)) {
      return res.data.map((file: any, index: number) => ({
        id: file.id || index + 1,
        name: file.name || file.filename || `File ${index + 1}`,
        path: file.path || ''
      }));
    }

    return [];
  },

  // Open paper using standardized API POST /api/files/open
  openPaper: async (fileId: number): Promise<ApiResponseSession> => {
    const files = await api.getFiles();
    const matchedFile = files.find(f => f.id === fileId);
    if (!matchedFile) {
      throw new Error(`File ID ${fileId} not found`);
    }

    // Call the correct POST /api/files/open endpoint
    await client.post('/api/files/open', { filename: matchedFile.name });

    // Retrieve the full session context that the frontend expects
    const res = await client.get<ApiResponseSession>('/api/session');
    return res.data;
  },

  // Get current session
  getSession: async (): Promise<ApiResponseSession> => {
    const res = await client.get<ApiResponseSession>('/api/session');
    return res.data;
  },

  // Mutate marks using standardized API POST /api/evaluation/marks
  mutateMarks: async (qNo: string, marks: number, actionType: string): Promise<ApiResponseSession> => {
    const sessionRes = await client.get<ApiResponseSession>('/api/session');
    const registerNumber = sessionRes.data.register_number;
    if (!registerNumber) {
      throw new Error("No active student session");
    }

    const currentMarks = sessionRes.data.question_marks[qNo] || 0;
    let target = currentMarks;

    const action = actionType.toLowerCase();
    if (action === 'give') {
      target = marks;
    } else if (action === 'add') {
      target = currentMarks + marks;
    } else if (action === 'reduce') {
      target = Math.max(0, currentMarks - marks);
    } else {
      throw new Error(`Invalid action type: ${actionType}`);
    }

    const section = qNo.startsWith('A') ? 'A' : (qNo.startsWith('B') ? 'B' : 'C');

    // Call the correct POST /api/evaluation/marks endpoint
    await client.post('/api/evaluation/marks', {
      register_number: registerNumber,
      question_no: qNo,
      section: section,
      marks: target
    });

    // Return the updated session
    const updatedSession = await client.get<ApiResponseSession>('/api/session');
    return updatedSession.data;
  },

  // [UNUSED] Duplicate revaluation helper — UI calls `updateRevaluation` below instead
  revaluateMarks: async (qNo: string, newMarks: number, reason: string): Promise<ApiResponseSession> => {
    const sessionRes = await client.get<ApiResponseSession>('/api/session');
    const registerNumber = sessionRes.data.register_number;
    if (!registerNumber) {
      throw new Error("No active student session");
    }

    // Call the correct POST /api/revaluation/update endpoint
    await client.post('/api/revaluation/update', {
      register_number: registerNumber,
      question_no: qNo,
      new_marks: newMarks,
      reason: reason
    });

    // Return the updated session
    const updatedSession = await client.get<ApiResponseSession>('/api/session');
    return updatedSession.data;
  },

  // Evaluate final results using standardized API POST /api/result/calculate/{register_number}
  getResults: async (): Promise<FinalResult> => {
    const sessionRes = await client.get<ApiResponseSession>('/api/session');
    const registerNumber = sessionRes.data.register_number;
    if (!registerNumber) {
      throw new Error("No active student session");
    }

    // Call the correct POST /api/result/calculate/{register_number} endpoint
    const res = await client.post<FinalResult>(`/api/result/calculate/${registerNumber}`);
    return res.data;
  },

  // Fetch revaluation audit logs using standardized API GET /api/revaluation/history/{register_number}
  getAuditHistory: async (registerNumber: string): Promise<RevaluationAudit[]> => {
    const res = await client.get<any>(`/api/revaluation/history/${encodeURIComponent(registerNumber)}`);
    return res.data.history || [];
  },

  // New requested API endpoints
  getEvaluation: async (register: string): Promise<any> => {
    const res = await client.get(`/api/evaluation/${register}`);
    return res.data;
  },

  getEvaluationStatus: async (register: string): Promise<any> => {
    const res = await client.get(`/api/evaluation/status/${register}`);
    return res.data;
  },

  checkAnswer: async (registerNumber: string, questionNo: string, studentAnswer?: string): Promise<any> => {
    const res = await client.post('/api/answerkey/check', {
      register_number: registerNumber,
      question_no: questionNo,
      student_answer: studentAnswer
    });
    return res.data;
  },

  getAttended: async (register: string): Promise<any> => {
    const res = await client.get(`/api/attended/${register}`);
    return res.data;
  },

  getResult: async (register: string): Promise<any> => {
    const res = await client.get(`/api/result/${register}`);
    return res.data;
  },

  updateRevaluation: async (registerNumber: string, questionNo: string, newMarks: number, reason: string): Promise<any> => {
    const res = await client.post('/api/revaluation/update', {
      register_number: registerNumber,
      question_no: questionNo,
      new_marks: newMarks,
      reason: reason
    });
    return res.data;
  },

  startVoice: async (): Promise<any> => {
    const res = await client.post('/api/voice/start');
    return res.data;
  },

  stopVoice: async (): Promise<any> => {
    const res = await client.post('/api/voice/stop');
    return res.data;
  },

  speak: async (text: string): Promise<any> => {
    const savedSpeed = localStorage.getItem('speech_speed');
    const savedVolume = localStorage.getItem('speech_volume');
    const rate = savedSpeed ? Math.round(120 * parseFloat(savedSpeed)) : 120;
    const volume = savedVolume ? parseFloat(savedVolume) : 1.0;
    const res = await client.post('/api/speak', { text, rate, volume });
    return res.data;
  },

  stopSpeak: async (): Promise<any> => {
    const res = await client.post('/api/speak/stop');
    return res.data;
  },

  exportExcel: (register: string): void => {
    window.open(`${API_BASE_URL}/api/export/excel/${register}`, '_blank');
  },

  exportPDF: (register: string): void => {
    window.open(`${API_BASE_URL}/api/export/pdf/${register}`, '_blank');
  },

  exportPrint: (register: string): void => {
    window.open(`${API_BASE_URL}/api/export/html/${register}`, '_blank');
  }
};
