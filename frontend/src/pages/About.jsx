import { useEffect, useState } from 'react';
import Card from '../components/common/Card';
import PageHeader from '../components/common/PageHeader';
import LoadingSpinner from '../components/common/LoadingSpinner';
import { fetchModelInfo } from '../api/modelApi';
import './About.css';

const TECH_STACK = [
  { name: 'React + Vite', role: 'Frontend SPA' },
  { name: 'Recharts', role: 'Data visualization' },
  { name: 'FastAPI', role: 'REST API backend' },
  { name: 'Scikit-learn', role: 'ML classifier' },
  { name: 'NLTK + VADER', role: 'NLP preprocessing & scoring' },
  { name: 'SQLite', role: 'Persistent storage' },
];

const SECTIONS = [
  {
    title: 'TF-IDF Vectorizer',
    content:
      'Term Frequency-Inverse Document Frequency converts text into numerical feature vectors. Terms that appear frequently in a document but rarely across the corpus receive higher weights, capturing discriminative vocabulary for sentiment.',
  },
  {
    title: 'Logistic Regression',
    content:
      'A linear classifier trained on TF-IDF features to predict sentiment classes (positive, negative, neutral). Outputs class probabilities used as confidence scores for each prediction.',
  },
  {
    title: 'VADER Sentiment',
    content:
      'Valence Aware Dictionary and sEntiment Reasoner provides real-time compound scores optimized for social media — handling emojis, slang, capitalization, and punctuation intensifiers.',
  },
  {
    title: 'Dataset',
    content:
      'The model is trained on labeled social-media-style text samples. For production use, replace with a larger corpus (e.g., Twitter Sentiment140, Reddit comments) to improve accuracy.',
  },
];

export default function About() {
  const [modelInfo, setModelInfo] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchModelInfo()
      .then(setModelInfo)
      .catch(() => setModelInfo(null))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="about animate-fade-in">
      <PageHeader
        title="About This Project"
        subtitle="Final Year B.Tech (AI & Data Science) — Sentiment Analysis on Social Media Using Machine Learning."
      />

      <Card title="Machine Learning Workflow" className="about__workflow-card">
        <div className="about__pipeline">
          {['Raw Text', 'Preprocess', 'TF-IDF', 'Logistic Regression', 'VADER', 'SQLite', 'Dashboard'].map(
            (step, i, arr) => (
              <span key={step} className="about__pipeline-step">
                {step}
                {i < arr.length - 1 && <span className="about__pipeline-arrow">→</span>}
              </span>
            )
          )}
        </div>
      </Card>

      <div className="about__grid">
        {SECTIONS.map((s) => (
          <Card key={s.title} title={s.title}>
            <p>{s.content}</p>
          </Card>
        ))}
      </div>

      <Card title="Technology Stack" className="about__tech">
        <div className="about__tech-grid">
          {TECH_STACK.map((t) => (
            <div key={t.name} className="about__tech-item">
              <strong>{t.name}</strong>
              <span>{t.role}</span>
            </div>
          ))}
        </div>
      </Card>

      {loading ? (
        <LoadingSpinner />
      ) : modelInfo ? (
        <Card title="Model Information" className="about__model">
          <div className="about__model-stats">
            <div><span>Algorithm</span><strong>{modelInfo.algorithm}</strong></div>
            <div><span>Vectorizer</span><strong>{modelInfo.vectorizer}</strong></div>
            <div><span>Accuracy</span><strong>{(modelInfo.accuracy * 100).toFixed(1)}%</strong></div>
            <div><span>Features</span><strong>{modelInfo.feature_count?.toLocaleString()}</strong></div>
            <div><span>Dataset</span><strong>{modelInfo.dataset_name}</strong></div>
            <div><span>VADER</span><strong>{modelInfo.vader_enabled ? 'Enabled' : 'Disabled'}</strong></div>
          </div>
          <h4>Preprocessing Steps</h4>
          <ol className="about__steps">
            {modelInfo.preprocessing_steps?.map((step) => (
              <li key={step}>{step.replace(/_/g, ' ')}</li>
            ))}
          </ol>
        </Card>
      ) : null}
    </div>
  );
}
