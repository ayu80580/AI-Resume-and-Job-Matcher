/** Main matching page component. */

import { useState } from 'react';
import { Send, Loader2, ArrowRight, Download } from 'lucide-react';
import { FileUpload } from '../components/FileUpload';
import { ScoreCard } from '../components/ScoreCard';
import { SkillTags } from '../components/SkillTags';
import { matchFiles, matchText, healthCheck } from '../services/api';
import type { MatchResponse } from '../types';

export const MatchPage: React.FC = () => {
  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [jobFile, setJobFile] = useState<File | null>(null);
  const [resumeText, setResumeText] = useState('');
  const [jobText, setJobText] = useState('');
  const [result, setResult] = useState<MatchResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'files' | 'text'>('files');
  const [modelReady, setModelReady] = useState(false);

  const checkModel = async () => {
    try {
      const health = await healthCheck();
      setModelReady(health.model_loaded);
    } catch {
      setModelReady(false);
    }
  };

  const handleMatchFiles = async () => {
    if (!resumeFile || !jobFile) {
      setError('Please upload both resume and job description files');
      return;
    }

    setIsLoading(true);
    setError(null);
    try {
      const response = await matchFiles(resumeFile, jobFile);
      setResult(response);
    } catch (err: unknown) {
      const errorMessage = err instanceof Error ? err.message : 'Matching failed';
      setError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  const handleMatchText = async () => {
    if (!resumeText.trim() || !jobText.trim()) {
      setError('Please enter both resume and job description text');
      return;
    }

    setIsLoading(true);
    setError(null);
    try {
      const response = await matchText({
        resume_text: resumeText,
        job_description_text: jobText,
      });
      setResult(response);
    } catch (err: unknown) {
      const errorMessage = err instanceof Error ? err.message : 'Matching failed';
      setError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  const handleDownload = () => {
    if (!result) return;
    const dataStr = JSON.stringify(result, null, 2);
    const dataUri = 'data:application/json;charset=utf-8,' + encodeURIComponent(dataStr);
    const exportFileDefaultName = 'match-result.json';
    const linkElement = document.createElement('a');
    linkElement.setAttribute('href', dataUri);
    linkElement.setAttribute('download', exportFileDefaultName);
    linkElement.click();
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center">
                <Send className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">AI Resume Job Matcher</h1>
                <p className="text-sm text-gray-500">
                  Upload your resume and job description to get a match score
                </p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <span className={`flex items-center gap-2 px-3 py-1 rounded-full text-sm ${
                modelReady
                  ? 'bg-green-100 text-green-800'
                  : 'bg-yellow-100 text-yellow-800'
              }`}>
                <span className={`w-2 h-2 rounded-full ${modelReady ? 'bg-green-500' : 'bg-yellow-500'}`} />
                {modelReady ? 'Model Ready' : 'Loading Model...'}
              </span>
              <button
                onClick={checkModel}
                className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100"
                aria-label="Check model status"
              >
                <ArrowRight className="w-5 h-5" />
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Tabs */}
        <div className="mb-8">
          <div className="flex gap-1 bg-gray-100 p-1 rounded-lg w-fit">
            <button
              onClick={() => setActiveTab('files')}
              className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                activeTab === 'files'
                  ? 'bg-white text-blue-600 shadow-sm'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              File Upload
            </button>
            <button
              onClick={() => setActiveTab('text')}
              className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                activeTab === 'text'
                  ? 'bg-white text-blue-600 shadow-sm'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              Text Input
            </button>
          </div>
        </div>

        {/* Input Section */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          {activeTab === 'files' ? (
            <>
              <FileUpload
                label="Resume"
                accept=".pdf,.docx,.doc,.txt"
                onFileSelect={setResumeFile}
                currentFile={resumeFile}
              />
              <FileUpload
                label="Job Description"
                accept=".pdf,.docx,.doc,.txt"
                onFileSelect={setJobFile}
                currentFile={jobFile}
              />
            </>
          ) : (
            <>
              <div className="bg-white rounded-xl shadow-sm border p-6 lg:col-span-2">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Resume Text</h3>
                <textarea
                  value={resumeText}
                  onChange={(e) => setResumeText(e.target.value)}
                  rows={12}
                  className="w-full p-4 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-mono text-sm resize-y"
                  placeholder="Paste your resume text here..."
                />
              </div>
              <div className="bg-white rounded-xl shadow-sm border p-6 lg:col-span-2">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Job Description Text</h3>
                <textarea
                  value={jobText}
                  onChange={(e) => setJobText(e.target.value)}
                  rows={12}
                  className="w-full p-4 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-mono text-sm resize-y"
                  placeholder="Paste the job description here..."
                />
              </div>
            </>
          )}
        </div>

        {/* Action Button */}
        <div className="flex justify-center mb-8">
          <button
            onClick={activeTab === 'files' ? handleMatchFiles : handleMatchText}
            disabled={isLoading || !modelReady || 
              (activeTab === 'files' && (!resumeFile || !jobFile)) ||
              (activeTab === 'text' && (!resumeText.trim() || !jobText.trim()))
            }
            className="px-8 py-3 bg-blue-600 text-white font-semibold rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center gap-2"
          >
            {isLoading ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                Analyzing...
              </>
            ) : (
              <>
                <Send className="w-5 h-5" />
                Analyze Match
              </>
            )}
          </button>
        </div>

        {/* Error Message */}
        {error && (
          <div className="mb-8 p-4 bg-red-50 border border-red-200 rounded-lg flex items-center gap-3 text-red-700">
            <AlertCircle className="w-5 h-5 flex-shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Results */}
        {result && (
          <div className="space-y-6 animate-fade-in">
            {/* Score Card */}
            <ScoreCard score={result.match_score} details={result.details} />

            {/* Skills Sections */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <SkillTags
                skills={result.matched_skills}
                type="matched"
                title="Matched Skills"
              />
              <SkillTags
                skills={result.missing_skills}
                type="missing"
                title="Missing Skills"
              />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <SkillTags
                skills={result.resume_skills}
                type="resume"
                title="All Resume Skills"
              />
              <SkillTags
                skills={result.job_skills}
                type="job"
                title="All Job Skills"
              />
            </div>

            {/* Download Button */}
            <div className="flex justify-center pt-4 border-t">
              <button
                onClick={handleDownload}
                className="px-6 py-2 bg-gray-100 text-gray-700 font-medium rounded-lg hover:bg-gray-200 transition-colors flex items-center gap-2"
              >
                <Download className="w-4 h-4" />
                Download Results (JSON)
              </button>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t py-6 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center text-gray-500 text-sm">
          Powered by AI Resume Job Matcher &mdash; Built with FastAPI, React, and Sentence Transformers
        </div>
      </footer>
    </div>
  );
};

// Add AlertCircle import
import { AlertCircle } from 'lucide-react';