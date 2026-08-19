import './WordCloud.css';

export default function WordCloud({ keywords = [] }) {
  if (!keywords.length) {
    return <p className="word-cloud__empty">No keywords extracted</p>;
  }

  const maxCount = Math.max(...keywords.map((k) => k.count));

  return (
    <div className="word-cloud">
      {keywords.map(({ word, count }) => {
        const scale = 0.75 + (count / maxCount) * 1.25;
        return (
          <span
            key={word}
            className="word-cloud__word"
            style={{ fontSize: `${scale}rem`, opacity: 0.5 + (count / maxCount) * 0.5 }}
            title={`${count} occurrences`}
          >
            {word}
          </span>
        );
      })}
    </div>
  );
}
