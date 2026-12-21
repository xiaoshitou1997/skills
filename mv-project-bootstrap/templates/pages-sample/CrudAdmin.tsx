import { useEffect, useState } from 'react';
import { Alert, Button, Dialog, DialogActions, DialogContent, DialogTitle, List, ListItem, ListItemText, MenuItem, Stack, TextField, Typography } from '@mui/material';
import { PageContainer, PageHeader, PageSection } from '@xiaoshitou1997/admin-kit';
import { intentKey } from './blogApi';
import type { Page } from './blogApi';

type Messages = Record<string, string>;

const errorMessage = (error: unknown, messages: Messages) => (error instanceof Error && error.message ? error.message : messages.error);

export interface CrudFieldOption {
  value: string;
  label: string;
}

export interface CrudField {
  key: string;
  label: string;
  required?: boolean;
  maxLength?: number;
  multiline?: boolean;
  options?: CrudFieldOption[];
}

export interface CrudAdminProps<Item extends Record<string, unknown>> {
  locale: string;
  title: string;
  fields: CrudField[];
  page: (pageNumber: number, locale: string) => Promise<Page<Item>>;
  save: (id: number | null, input: Record<string, string>, locale: string, key: string) => Promise<unknown>;
  remove: (id: number, locale: string) => Promise<unknown>;
  messages: Messages;
  renderSecondary?: (item: Item) => string;
}

export function CrudAdmin<Item extends Record<string, unknown>>({ locale, title, fields, page, save, remove, messages, renderSecondary }: CrudAdminProps<Item>) {
  const [pageNumber, setPage] = useState(1);
  const [data, setData] = useState<Page<Item> | null>(null);
  const [editing, setEditing] = useState<Item | 'new' | null>(null);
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
      .catch((e: unknown) => { if (!controller.signal.aborted) setError(errorMessage(e, messages)); })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pageNumber, locale, revision]);

  const refresh = () => setRevision((n) => n + 1);

  const saveNow = async () => {
    for (const field of fields) {
      if (field.required && !String(input[field.key] ?? '').trim()) { setError(messages.required); return; }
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
      setError(errorMessage(e, messages));
    } finally {
      setBusy(false);
    }
  };

  const removeNow = async (item: Item) => {
    if (!window.confirm(messages.confirmDelete)) return;
    setBusy(true);
    setError('');
    try {
      await remove(item.id as number, locale);
      if ((data?.items.length ?? 0) <= 1 && pageNumber > 1) setPage(pageNumber - 1); else refresh();
    } catch (e) {
      setError(errorMessage(e, messages));
    } finally {
      setBusy(false);
    }
  };

  return (
    <PageContainer sx={{ p: 0 }}>
      <PageHeader title={title} actions={<Button variant="contained" onClick={() => { const next: Record<string, string> = {}; for (const f of fields) next[f.key] = f.options?.[0]?.value ?? ''; setInput(next); setEditing('new'); setError(''); }}>{messages.create}</Button>} />
      <PageSection title={title}>
        {error && <Alert severity="error">{error}</Alert>}
        {loading && <Typography role="status">{messages.loading}</Typography>}
        {!loading && data && (data.items.length ? (
          <List>
            {data.items.map((item) => (
              <ListItem key={String(item.id)} divider>
                <ListItemText primary={String(item[fields[0].key] ?? '')} secondary={renderSecondary ? renderSecondary(item) : undefined} />
                <Stack direction="row">
                  <Button onClick={() => { const next: Record<string, string> = {}; for (const f of fields) next[f.key] = String(item[f.key] ?? ''); setInput(next); setEditing(item); setError(''); }}>{messages.edit}</Button>
                  <Button color="error" disabled={busy} onClick={() => void removeNow(item)}>{messages.delete}</Button>
                </Stack>
              </ListItem>
            ))}
          </List>
        ) : <Typography>{messages.empty}</Typography>)}
        {data && data.total > data.pageSize && (
          <Typography component="div" sx={{ mt: 2 }}>
            <Button onClick={() => setPage(data.pageNumber - 1)} disabled={data.pageNumber <= 1}>{messages.previous}</Button>
            <Button onClick={() => setPage(data.pageNumber + 1)} disabled={data.pageNumber >= Math.ceil(data.total / data.pageSize)}>{messages.next}</Button>
          </Typography>
        )}
      </PageSection>
      <Dialog open={editing !== null} onClose={busy ? undefined : () => setEditing(null)} fullWidth>
        <DialogTitle>{editing === 'new' ? messages.create : messages.edit} {title}</DialogTitle>
        <DialogContent>
          <Stack spacing={2} sx={{ pt: 1 }}>
            {error && <Alert severity="error">{error}</Alert>}
            {fields.map((field) => (
              <TextField
                key={field.key}
                autoFocus={field === fields[0]}
                required={field.required}
                select={Boolean(field.options)}
                multiline={field.multiline}
                minRows={field.multiline ? 4 : undefined}
                slotProps={field.maxLength ? { htmlInput: { maxLength: field.maxLength } } : undefined}
                label={field.label}
                value={input[field.key] ?? ''}
                onChange={(e) => setInput({ ...input, [field.key]: e.target.value })}
              >
                {(field.options ?? []).map((option) => <MenuItem key={option.value} value={option.value}>{option.label}</MenuItem>)}
              </TextField>
            ))}
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button disabled={busy} onClick={() => setEditing(null)}>{messages.cancel}</Button>
          <Button disabled={busy} variant="contained" onClick={() => void saveNow()}>{messages.save}</Button>
        </DialogActions>
      </Dialog>
    </PageContainer>
  );
}
