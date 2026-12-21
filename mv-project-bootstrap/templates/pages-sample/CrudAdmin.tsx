import { useEffect, useState } from 'react';
import { Alert, Button, Dialog, DialogActions, DialogContent, DialogTitle, List, ListItem, ListItemText, Stack, TextField, Typography } from '@mui/material';
import { PageContainer, PageHeader, PageSection } from '@xiaoshitou1997/admin-kit';
import { intentKey } from './appApi';
import type { Page } from './appApi';

type T = Record<string, string>;

const errorMessage = (error: unknown, t: T) => (error instanceof Error && error.message ? error.message : t.error);

export interface CrudField {
  key: string;
  label: string;
  required?: boolean;
  maxLength?: number;
  multiline?: boolean;
  type?: 'text' | 'password' | 'date';
}

export interface CrudAdminProps {
  locale: string;
  title: string;
  resource: string;
  fields: CrudField[];
  page: (pageNumber: number, locale: string) => Promise<Page<Record<string, unknown>>>;
  save: (id: number | null, input: Record<string, string>, locale: string, key: string) => Promise<unknown>;
  remove: (id: number, locale: string) => Promise<unknown>;
  messages: T;
  renderPrimary?: (item: Record<string, unknown>) => string;
  renderSecondary?: (item: Record<string, unknown>) => string;
}

function Pager({ page, onChange }: { page: Page<unknown>; onChange: (page: number) => void }) {
  return page.total > page.pageSize ? (
    <Typography component="div" sx={{ mt: 2 }}>
      <Button onClick={() => onChange(page.pageNumber - 1)} disabled={page.pageNumber <= 1}>{t2(page, 'prev')}</Button>
      <Button onClick={() => onChange(page.pageNumber + 1)} disabled={page.pageNumber >= Math.ceil(page.total / page.pageSize)}>{t2(page, 'next')}</Button>
    </Typography>
  ) : null;
}

const t2 = (page: Page<unknown>, key: 'prev' | 'next') => (key === 'prev' ? '<' : '>');

export function CrudAdmin({ locale, title, resource, fields, page, save, remove, messages: t, renderPrimary, renderSecondary }: CrudAdminProps) {
  const [pageNumber, setPage] = useState(1);
  const [data, setData] = useState<Page<Record<string, unknown>> | null>(null);
  const [editing, setEditing] = useState<Record<string, unknown> | 'new' | null>(null);
  const [input, setInput] = useState<Record<string, string>>({});
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [revision, setRevision] = useState(0);
  const [intent, setIntent] = useState<{ signature: string; key: string } | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    setError('');
    void page(pageNumber, locale)
      .then(setData)
      .catch((e: unknown) => { if (!controller.signal.aborted) setError(errorMessage(e, t)); })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pageNumber, locale, revision]);

  const refresh = () => setRevision((n) => n + 1);

  const saveNow = async () => {
    for (const field of fields) {
      if (field.required && !String(input[field.key] ?? '').trim()) { setError(t.required); return; }
    }
    const id = editing === 'new' || !editing ? null : (editing.id as number);
    const signature = `${id}:${JSON.stringify(input)}`;
    const key = intent?.signature === signature ? intent.key : intentKey();
    setIntent({ signature, key });
    setBusy(true);
    setError('');
    try {
      await save(id, { ...input }, locale, key);
      setEditing(null);
      setIntent(null);
      refresh();
    } catch (e) {
      setError(errorMessage(e, t));
    } finally {
      setBusy(false);
    }
  };

  const removeNow = async (item: Record<string, unknown>) => {
    if (!window.confirm(t.confirmDelete)) return;
    setBusy(true);
    setError('');
    try {
      await remove(item.id as number, locale);
      refresh();
    } catch (e) {
      setError(errorMessage(e, t));
    } finally {
      setBusy(false);
    }
  };

  const primary = renderPrimary ?? ((item: Record<string, unknown>) => String(item[fields[0].key] ?? ''));
  const secondary = renderSecondary ?? (() => '');

  return (
    <PageContainer sx={{ p: 0 }}>
      <PageHeader title={title} actions={<Button variant="contained" onClick={() => { setInput({}); setEditing('new'); setError(''); }}>{t.create}</Button>} />
      <PageSection title={title}>
        {error && <Alert severity="error">{error}</Alert>}
        {loading && <Typography role="status">{t.loading}</Typography>}
        {!loading && data && (data.items.length ? (
          <List>
            {data.items.map((item) => (
              <ListItem key={String(item.id)} divider>
                <ListItemText primary={primary(item)} secondary={secondary(item)} />
                <Stack direction="row">
                  <Button onClick={() => { const next: Record<string, string> = {}; for (const f of fields) next[f.key] = String(item[f.key] ?? ''); setInput(next); setEditing(item); setError(''); }}>{t.edit}</Button>
                  <Button color="error" disabled={busy} onClick={() => void removeNow(item)}>{t.delete}</Button>
                </Stack>
              </ListItem>
            ))}
          </List>
        ) : <Typography>{t.empty}</Typography>)}
        {data && <Pager page={data} onChange={setPage} />}
      </PageSection>
      <Dialog open={editing !== null} onClose={busy ? undefined : () => setEditing(null)} fullWidth>
        <DialogTitle>{editing === 'new' ? t.create : t.edit} {title}</DialogTitle>
        <DialogContent>
          <Stack spacing={2} sx={{ pt: 1 }}>
            {error && <Alert severity="error">{error}</Alert>}
            {fields.map((field) => (
              <TextField
                key={field.key}
                autoFocus={field === fields[0]}
                required={field.required}
                multiline={field.multiline}
                minRows={field.multiline ? 4 : undefined}
                type={field.type ?? 'text'}
                slotProps={field.maxLength ? { htmlInput: { maxLength: field.maxLength } } : undefined}
                label={field.label}
                value={input[field.key] ?? ''}
                onChange={(e) => setInput({ ...input, [field.key]: e.target.value })}
              />
            ))}
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button disabled={busy} onClick={() => setEditing(null)}>{t.cancel}</Button>
          <Button disabled={busy} variant="contained" onClick={() => void saveNow()}>{t.save}</Button>
        </DialogActions>
      </Dialog>
      <Typography component="span" sx={{ display: 'none' }}>{resource}</Typography>
    </PageContainer>
  );
}
