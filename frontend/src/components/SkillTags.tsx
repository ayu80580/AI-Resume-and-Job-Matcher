/** Skill tags component for displaying skills. */

import { CheckCircle, XCircle, MinusCircle } from 'lucide-react';

interface SkillTagProps {
  skill: string;
  type: 'matched' | 'missing' | 'resume' | 'job';
}

export const SkillTag: React.FC<SkillTagProps> = ({ skill, type }) => {
  const styles = {
    matched: 'bg-green-100 text-green-800 border-green-200',
    missing: 'bg-red-100 text-red-800 border-red-200',
    resume: 'bg-blue-100 text-blue-800 border-blue-200',
    job: 'bg-purple-100 text-purple-800 border-purple-200',
  };

  const icons = {
    matched: <CheckCircle className="w-3.5 h-3.5" />,
    missing: <XCircle className="w-3.5 h-3.5" />,
    resume: <MinusCircle className="w-3.5 h-3.5" />,
    job: <MinusCircle className="w-3.5 h-3.5" />,
  };

  const labels = {
    matched: 'Matched',
    missing: 'Missing',
    resume: 'Resume',
    job: 'Job',
  };

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-medium border ${styles[type]}`}
      title={labels[type]}
    >
      {icons[type]}
      {skill}
    </span>
  );
};

interface SkillTagsProps {
  skills: string[];
  type: 'matched' | 'missing' | 'resume' | 'job';
  title: string;
  maxDisplay?: number;
}

export const SkillTags: React.FC<SkillTagsProps> = ({
  skills,
  type,
  title,
  maxDisplay = 20,
}) => {
  if (skills.length === 0) {
    return (
      <div className="bg-white rounded-xl shadow-sm border p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">{title}</h3>
        <p className="text-gray-500 text-center py-8">
          No {title.toLowerCase()} found
        </p>
      </div>
    );
  }

  const displaySkills = skills.slice(0, maxDisplay);
  const remaining = skills.length - maxDisplay;

  return (
    <div className="bg-white rounded-xl shadow-sm border p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
        <span className="px-2 py-1 text-xs font-medium bg-gray-100 text-gray-700 rounded-full">
          {skills.length}
        </span>
      </div>
      <div className="flex flex-wrap gap-2">
        {displaySkills.map((skill) => (
          <SkillTag key={skill} skill={skill} type={type} />
        ))}
        {remaining > 0 && (
          <span className="px-3 py-1 text-sm font-medium text-gray-500 bg-gray-100 rounded-full">
            +{remaining} more
          </span>
        )}
      </div>
    </div>
  );
};