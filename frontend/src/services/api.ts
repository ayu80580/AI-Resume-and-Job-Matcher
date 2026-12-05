/** API service for communicating with the backend. */

import axios from 'axios';
import type { MatchRequest, MatchResponse, MatchResult, HealthResponse } from '../types';

const API_BASE_URL = '/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const healthCheck = async (): Promise<HealthResponse> => {
  const response = await api.get<HealthResponse>('/health');
  return response.data;
};

export const matchText = async (request: MatchRequest): Promise<MatchResponse> => {
  const response = await api.post<MatchResponse>('/match/text', request);
  return response.data;
};

export const matchFiles = async (
  resumeFile: File,
  jobDescriptionFile: File
): Promise<MatchResponse> => {
  const formData = new FormData();
  formData.append('resume_file', resumeFile);
  formData.append('job_description_file', jobDescriptionFile);

  const response = await api.post<MatchResponse>('/match/files', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const getMatches = async (
  skip = 0,
  limit = 10
): Promise<MatchResult[]> => {
  const response = await api.get<MatchResult[]>('/matches', {
    params: { skip, limit },
  });
  return response.data;
};

export const getMatch = async (matchId: number): Promise<MatchResult> => {
  const response = await api.get<MatchResult>(`/matches/${matchId}`);
  return response.data;
};

export default api;