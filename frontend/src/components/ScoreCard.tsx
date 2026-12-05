/** Score card component for displaying match score. */

import { Target, TrendingUp, AlertCircle } from 'lucide-react';

interface ScoreCardProps {
  score: number;
  details: Record<string, unknown>;
}

export const ScoreCard: React.FC<ScoreCardProps> = ({ score, details }) => {
  const getScoreColor = (s: number) => {
    if (s >= 80) return 'text-green-600 bg-green-100';
    if (s >= 60) return 'text-yellow-600 bg-yellow-100';
    if (s >= 40) return 'text-orange-600 bg-orange-100';
    return 'text-red-600 bg-red-100';
  };

  const getScoreIcon = (s: number) => {
    if (s >= 70) return <Target className="w-8 h-8" />;
    if (s >= 40) return <TrendingUp className="w-8 h-8" />;
    return <AlertCircle className="w-8 h-8" />;
  };

  const semanticScore = details.semantic_score as number | undefined;
  const keywordScore = details.keyword_score as number | undefined;

  return (
    <div className="bg-white rounded-xl shadow-sm border p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-semibold text-gray-900">Match Score</h2>
        <div className={`${getScoreColor(score)} p-3 rounded-full`}>
          {getScoreIcon(score)}
        </div>
      </div>

      <div className="relative mb-6">
        <svg className="w-full h-32 transform -rotate-90" viewBox="0 0 100 100">
          <circle
            cx="50"
            cy="50"
            r="45"
            fill="none"
            stroke="#e5e7eb"
            strokeWidth="8"
          />
          <circle
            cx="50"
            cy="50"
            r="45"
            fill="none"
            stroke={getScoreColor(score).replace('bg-', 'text-').replace('text-', '')}
            strokeWidth="8"
            strokeDasharray={`${(score / 100) * 283} 283`}
            strokeLinecap="round"
            className="transition-all duration-1000 ease-out"
            style={{
              stroke: score >= 80 ? '#16a34a' : score >= 60 ? '#ca8a04' : score >= 40 ? '#ea580c' : '#dc2626',
            }}
          />
        </svg>
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="text-4xl font-bold text-gray-900">{score.toFixed(1)}%</span>
        </div>
      </div>

      {(semanticScore || keywordScore) && (
        <div className="grid grid-cols-2 gap-4 pt-4 border-t">
          <div className="text-center p-3 bg-gray-50 rounded-lg">
            <p className="text-sm text-gray-600">Semantic Match</p>
            <p className="text-2xl font-bold text-blue-600">
              {semanticScore?.toFixed(1)}%
            </p>
          </div>
          <div className="text-center p-3 bg-gray-50 rounded-lg">
            <p className="text-sm text-gray-600">Keyword Match</p>
            <p className="text-2xl font-bold text-purple-600">
              {keywordScore?.toFixed(1)}%
            </p>
          </div>
        </div>
      )}
    </div>
  );
};