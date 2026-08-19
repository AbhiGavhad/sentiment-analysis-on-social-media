import { useState } from 'react';
import Card from '../components/common/Card';
import Button from '../components/common/Button';
import Input from '../components/common/Input';
import PageHeader from '../components/common/PageHeader';
import { submitContact } from '../api/modelApi';
import './Contact.css';

export default function Contact() {
  const [form, setForm] = useState({ name: '', email: '', subject: '', message: '' });
  const [errors, setErrors] = useState({});
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);

  const validate = () => {
    const e = {};
    if (form.name.trim().length < 2) e.name = 'Name must be at least 2 characters';
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email)) e.email = 'Valid email required';
    if (form.subject.trim().length < 3) e.subject = 'Subject must be at least 3 characters';
    if (form.message.trim().length < 10) e.message = 'Message must be at least 10 characters';
    setErrors(e);
    return Object.keys(e).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;
    setLoading(true);
    setSuccess('');
    setErrors({});
    try {
      const res = await submitContact(form);
      setSuccess(res.message);
      setForm({ name: '', email: '', subject: '', message: '' });
    } catch (err) {
      setErrors({ form: err.message });
    } finally {
      setLoading(false);
    }
  };

  const update = (field) => (e) => {
    setForm({ ...form, [field]: e.target.value });
    if (errors[field]) setErrors({ ...errors, [field]: undefined });
  };

  return (
    <div className="contact animate-fade-in">
      <PageHeader
        title="Contact Us"
        subtitle="Questions about the project, dataset, or deployment? Send us a message."
      />

      <div className="contact__layout">
        <Card title="Get in Touch" subtitle="We typically respond within 24–48 hours.">
          {success && <div className="contact__success" role="status">{success}</div>}
          {errors.form && <div className="contact__error" role="alert">{errors.form}</div>}
          <form className="contact__form" onSubmit={handleSubmit} noValidate>
            <Input label="Name" value={form.name} onChange={update('name')} error={errors.name} required />
            <Input label="Email" type="email" value={form.email} onChange={update('email')} error={errors.email} required />
            <Input label="Subject" value={form.subject} onChange={update('subject')} error={errors.subject} required />
            <div className="input-group">
              <label className="input-group__label" htmlFor="message">Message</label>
              <textarea
                id="message"
                className={`contact__textarea ${errors.message ? 'input-group__input--error' : ''}`}
                value={form.message}
                onChange={update('message')}
                rows={6}
                required
              />
              {errors.message && <span className="input-group__error">{errors.message}</span>}
            </div>
            <Button type="submit" loading={loading} size="lg">Send Message</Button>
          </form>
        </Card>

        <Card title="Project Info" className="contact__info">
          <ul>
            <li><strong>Project:</strong> Sentiment Analysis on Social Media</li>
            <li><strong>Degree:</strong> B.Tech AI & Data Science</li>
            <li><strong>Stack:</strong> React, FastAPI, Scikit-learn</li>
            <li><strong>API Docs:</strong> localhost:8000/docs</li>
          </ul>
        </Card>
      </div>
    </div>
  );
}
