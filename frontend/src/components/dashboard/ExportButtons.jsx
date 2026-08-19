import Button from '../common/Button';
import { useToast } from '../../context/ToastContext';

function downloadBlob(content, filename, type) {
  const blob = new Blob([content], { type });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}

function buildCsv(data) {
  const headers = ['text', 'positive_score', 'negative_score', 'neutral_score', 'compound_score', 'predicted_label'];
  const rows = data.comments.map((c) =>
    headers.map((h) => `"${String(c[h]).replace(/"/g, '""')}"`).join(',')
  );
  return [headers.join(','), ...rows].join('\n');
}

function buildPdfContent(data) {
  const { summary, query, input_type, created_at } = data;
  return [
    'Sentiment Analysis Report',
    '========================',
    `Query: ${query}`,
    `Type: ${input_type}`,
    `Date: ${new Date(created_at).toLocaleString()}`,
    '',
    'Summary',
    `Total Comments: ${summary.total_comments}`,
    `Positive: ${summary.positive_percent}%`,
    `Negative: ${summary.negative_percent}%`,
    `Neutral: ${summary.neutral_percent}%`,
    `Average Score: ${summary.average_compound}`,
    '',
    'Top Keywords:',
    ...summary.top_keywords.map((k) => `  ${k.word}: ${k.count}`),
  ].join('\n');
}

export default function ExportButtons({ data }) {
  const { showToast } = useToast();

  const exportCsv = () => {
    downloadBlob(buildCsv(data), `sentiment-${data.id}.csv`, 'text/csv');
    showToast('CSV downloaded', 'success');
  };

  const exportPdf = () => {
    downloadBlob(buildPdfContent(data), `sentiment-${data.id}.txt`, 'text/plain');
    showToast('Report downloaded', 'success');
  };

  const exportJson = () => {
    downloadBlob(JSON.stringify(data, null, 2), `sentiment-${data.id}.json`, 'application/json');
    showToast('JSON downloaded', 'success');
  };

  return (
    <div className="export-buttons">
      <Button variant="secondary" onClick={exportCsv}>Export CSV</Button>
      <Button variant="secondary" onClick={exportPdf}>Export Report</Button>
      <Button variant="secondary" onClick={exportJson}>Download JSON</Button>
    </div>
  );
}
