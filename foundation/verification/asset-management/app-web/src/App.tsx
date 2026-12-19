import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import {
  createAdminApi,
  AuthProvider,
  AppShell,
  LoginPage,
  RequireAuth,
  RequirePermission,
  useAuth,
  useHashRoute,
  formatApiError,
} from '@xiaoshitou1997/app-shell';
import { ApiError, StaleResultError, latestOnly, newIdempotencyKey } from '@xiaoshitou1997/core';
import {
  Alert,
  CssBaseline,
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  Stack,
  TextField,
} from '@mui/material';
import { ThemeProvider } from '@mui/material/styles';
import { createMvTheme, MV_THEME_COLORS, resolveThemeColor } from '@xiaoshitou1997/mui-theme';
import {
  ActionButton,
  DetailSection,
  EmptyState,
  ErrorState,
  LoadingState,
  PageContainer,
  PageHeader,
  PageSection,
  ProTable,
  SearchForm,
  StatusBadge,
  ToastProvider,
  useToast,
} from '@xiaoshitou1997/admin-kit';
import type { ProColumn } from '@xiaoshitou1997/admin-kit';
import {
  APPEARANCE_STORAGE,
  initialLocale,
  initialThemeColor,
  initialThemePreference,
  nextThemePreference,
  resolveMode,
  writeStored,
} from './appearance';
import type { ThemeModePreference } from './appearance';
import { fillTemplate, messagesFor } from './i18n';
import type { AppLocale, AppMessages, ThemeColorKey } from './i18n';
import {
  NEXT_STATUSES,
  STATUS_META,
  STATUS_OPTIONS,
  createAssetApi,
  isForbidden,
  isNotFound,
} from './assets';
import type { Asset, AssetPage, AssetStatus } from './assets';

const adminApi = createAdminApi({ baseUrl: '/api/v1' });
const assetApi = createAssetApi(adminApi);

interface NavigateFn {
  (target: string): void;
}

export interface AssetFormValues {
  code: string;
  name: string;
  category: string;
  location: string;
  owner: string;
}

function formatDateTime(value: string | null | undefined): string {
  if (!value) return '—';
  return value.replace('T', ' ').slice(0, 19);
}

function validateAsset(values: AssetFormValues, t: AppMessages): Partial<Record<keyof AssetFormValues, string>> {
  const errors: Partial<Record<keyof AssetFormValues, string>> = {};
  if (!values.code.trim()) errors.code = t.codeRequired;
  else if (values.code.trim().length > 64) errors.code = t.codeTooLong;
  if (!values.name.trim()) errors.name = t.nameRequired;
  else if (values.name.trim().length > 128) errors.name = t.nameTooLong;
  if (!values.category.trim()) errors.category = t.categoryRequired;
  else if (values.category.trim().length > 64) errors.category = t.categoryTooLong;
  if (values.location.trim().length > 128) errors.location = t.locationTooLong;
  if (values.owner.trim().length > 64) errors.owner = t.ownerTooLong;
  return errors;
}

export function AssetForm({
  initial,
  submitLabel,
  submitting = false,
  error,
  onSubmit,
  onCancel,
  idPrefix = 'asset',
  locale = 'zh-CN',
}: {
  initial?: Partial<AssetFormValues>;
  submitLabel?: string;
  submitting?: boolean;
  error?: string | null;
  onSubmit: (values: AssetFormValues) => void;
  onCancel: () => void;
  idPrefix?: string;
  locale?: AppLocale;
}) {
  const t = messagesFor(locale);
  const [values, setValues] = useState<AssetFormValues>({
    code: initial?.code ?? '',
    name: initial?.name ?? '',
    category: initial?.category ?? '',
    location: initial?.location ?? '',
    owner: initial?.owner ?? '',
  });
  const [fieldErrors, setFieldErrors] = useState<Partial<Record<keyof AssetFormValues, string>>>({});

  function updateField(field: keyof AssetFormValues, value: string) {
    setValues((current) => ({ ...current, [field]: value }));
    setFieldErrors((current) => ({ ...current, [field]: undefined }));
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const errors = validateAsset(values, t);
    setFieldErrors(errors);
    if (Object.keys(errors).length > 0) return;
    onSubmit({
      code: values.code.trim(),
      name: values.name.trim(),
      category: values.category.trim(),
      location: values.location.trim(),
      owner: values.owner.trim(),
    });
  }

  return (
    <form className="asset-form" onSubmit={handleSubmit} noValidate>
      {error ? <ErrorState title={t.saveFailed} description={error} locale={locale} /> : null}
      <div className="asset-form-grid">
        <TextField
          label={t.codeLabel}
          id={`${idPrefix}-code`}
          name="code"
          value={values.code}
          required
          fullWidth
          error={Boolean(fieldErrors.code)}
          helperText={fieldErrors.code}
          onChange={(event) => updateField('code', event.target.value)}
          placeholder={t.codePlaceholder}
          slotProps={{ htmlInput: { maxLength: 64 } }}
        />
        <TextField
          label={t.nameLabel}
          id={`${idPrefix}-name`}
          name="name"
          value={values.name}
          required
          fullWidth
          error={Boolean(fieldErrors.name)}
          helperText={fieldErrors.name}
          onChange={(event) => updateField('name', event.target.value)}
          placeholder={t.namePlaceholder}
          slotProps={{ htmlInput: { maxLength: 128 } }}
        />
        <TextField
          label={t.categoryLabel}
          id={`${idPrefix}-category`}
          name="category"
          value={values.category}
          required
          fullWidth
          error={Boolean(fieldErrors.category)}
          helperText={fieldErrors.category}
          onChange={(event) => updateField('category', event.target.value)}
          placeholder={t.categoryPlaceholder}
          slotProps={{ htmlInput: { maxLength: 64 } }}
        />
        <TextField
          label={t.locationLabel}
          id={`${idPrefix}-location`}
          name="location"
          value={values.location}
          fullWidth
          error={Boolean(fieldErrors.location)}
          helperText={fieldErrors.location}
          onChange={(event) => updateField('location', event.target.value)}
          placeholder={t.locationPlaceholder}
          slotProps={{ htmlInput: { maxLength: 128 } }}
        />
        <TextField
          label={t.ownerLabel}
          id={`${idPrefix}-owner`}
          name="owner"
          value={values.owner}
          fullWidth
          error={Boolean(fieldErrors.owner)}
          helperText={fieldErrors.owner}
          onChange={(event) => updateField('owner', event.target.value)}
          placeholder={t.ownerPlaceholder}
          slotProps={{ htmlInput: { maxLength: 64 } }}
        />
      </div>
      <div className="asset-actions">
        <ActionButton type="submit" loading={submitting}>{submitLabel ?? t.save}</ActionButton>
        <ActionButton variant="secondary" onClick={onCancel} disabled={submitting}>{t.cancel}</ActionButton>
      </div>
    </form>
  );
}

interface ListQuery {
  pageNumber: number;
  pageSize: number;
  keyword: string;
  status: AssetStatus | '';
}

type ListState =
  | { kind: 'loading' }
  | { kind: 'ready'; page: AssetPage }
  | { kind: 'forbidden' }
  | { kind: 'error'; error: unknown };

export function AssetListPage({ navigate, locale = 'zh-CN' }: { navigate: NavigateFn; locale?: AppLocale }) {
  const t = messagesFor(locale);
  const [draftKeyword, setDraftKeyword] = useState('');
  const [draftStatus, setDraftStatus] = useState<AssetStatus | ''>('');
  const [query, setQuery] = useState<ListQuery>({ pageNumber: 1, pageSize: 10, keyword: '', status: '' });
  const [state, setState] = useState<ListState>({ kind: 'loading' });
  const listLatest = useMemo(
    () => latestOnly((params: ListQuery) => assetApi.list({
      pageNumber: params.pageNumber,
      pageSize: params.pageSize,
      keyword: params.keyword || undefined,
      status: params.status || undefined,
    })),
    [],
  );

  const load = useCallback((params: ListQuery) => {
    setState({ kind: 'loading' });
    listLatest(params)
      .then((page) => setState({ kind: 'ready', page }))
      .catch((error: unknown) => {
        if (error instanceof StaleResultError) return;
        if (isForbidden(error)) {
          setState({ kind: 'forbidden' });
          return;
        }
        setState({ kind: 'error', error });
      });
  }, [listLatest]);

  useEffect(() => {
    load(query);
  }, [load, query]);

  const applyFilters = () => {
    setQuery((current) => ({
      ...current,
      keyword: draftKeyword.trim(),
      status: draftStatus,
      pageNumber: 1,
    }));
  };

  const resetFilters = () => {
    setDraftKeyword('');
    setDraftStatus('');
    setQuery((current) => ({ ...current, keyword: '', status: '', pageNumber: 1 }));
  };

  const hasFilters = query.keyword !== '' || query.status !== '';
  const columns: ProColumn<Asset>[] = [
    { field: 'code', title: t.codeLabel, width: 140 },
    { field: 'name', title: t.nameLabel, flex: 1 },
    { field: 'category', title: t.categoryLabel, width: 120 },
    { field: 'location', title: t.locationLabel, flex: 1, render: (row) => row.location || '—' },
    { field: 'owner', title: t.ownerLabel, width: 120, render: (row) => row.owner || '—' },
    {
      field: 'status',
      title: t.statusLabel,
      width: 120,
      render: (row) => (
        <StatusBadge tone={STATUS_META[row.status].tone}>{t.statuses[row.status]}</StatusBadge>
      ),
    },
    {
      field: 'actions',
      title: t.actionsLabel,
      width: 170,
      sortable: false,
      render: (row) => (
        <div className="asset-row-actions">
          <ActionButton variant="secondary" size="sm" onClick={() => navigate(`#/assets/${row.id}`)}>{t.details}</ActionButton>
          <ActionButton variant="secondary" size="sm" onClick={() => navigate(`#/assets/${row.id}/edit`)}>{t.edit}</ActionButton>
        </div>
      ),
    },
  ];

  return (
    <>
      <PageHeader
        title={t.listTitle}
        subtitle={t.listSubtitle}
        actions={<ActionButton onClick={() => navigate('#/assets/new')}>{t.createAsset}</ActionButton>}
      />
      <PageSection>
        <SearchForm onSubmit={applyFilters} onReset={resetFilters} locale={locale}>
          <TextField
            label={t.keywordLabel}
            id="asset-filter-keyword"
            name="keyword"
            size="small"
            value={draftKeyword}
            onChange={(event) => setDraftKeyword(event.target.value)}
            placeholder={t.keywordPlaceholder}
            sx={{ minWidth: 220 }}
          />
          <FormControl size="small" sx={{ minWidth: 160 }}>
            <InputLabel id="asset-filter-status-label">{t.statusLabel}</InputLabel>
            <Select
              labelId="asset-filter-status-label"
              id="asset-filter-status"
              name="status"
              label={t.statusLabel}
              value={draftStatus}
              onChange={(event) => setDraftStatus(event.target.value as AssetStatus | '')}
            >
              <MenuItem value="">{t.allStatuses}</MenuItem>
              {STATUS_OPTIONS.map((status) => (
                <MenuItem key={status} value={status}>{t.statuses[status]}</MenuItem>
              ))}
            </Select>
          </FormControl>
        </SearchForm>
      </PageSection>
      <div className="asset-content">
        {state.kind === 'loading' ? (
          <PageSection><LoadingState text={t.loadingList} locale={locale} /></PageSection>
        ) : null}
        {state.kind === 'forbidden' ? (
          <PageSection>
            <ErrorState title={t.forbiddenTitle} description={t.forbiddenList} locale={locale} />
          </PageSection>
        ) : null}
        {state.kind === 'error' ? (
          <PageSection>
            <ErrorState
              title={t.loadListFailed}
              description={formatApiError(state.error, t.tryAgain)}
              onRetry={() => load(query)}
              locale={locale}
            />
          </PageSection>
        ) : null}
        {state.kind === 'ready' ? (
          state.page.total === 0 ? (
            <PageSection>
              <EmptyState
                title={hasFilters ? t.noMatchesTitle : t.noAssetsTitle}
                description={hasFilters ? t.noMatchesDescription : t.noAssetsDescription}
                action={(
                  <ActionButton onClick={() => (hasFilters ? resetFilters() : navigate('#/assets/new'))}>
                    {hasFilters ? t.resetFilters : t.createAsset}
                  </ActionButton>
                )}
                locale={locale}
              />
            </PageSection>
          ) : (
            <PageSection>
              <ProTable
                rows={state.page.items}
                columns={columns}
                getRowId={(row) => row.id}
                pagination={{
                  page: state.page.pageNumber - 1,
                  pageSize: state.page.pageSize,
                  rowCount: state.page.total,
                }}
                onPaginationChange={({ page, pageSize }) => setQuery((current) => ({
                  ...current,
                  pageNumber: page + 1,
                  pageSize,
                }))}
                locale={locale}
              />
            </PageSection>
          )
        ) : null}
      </div>
    </>
  );
}

export function AssetCreatePage({ navigate, locale = 'zh-CN' }: { navigate: NavigateFn; locale?: AppLocale }) {
  const t = messagesFor(locale);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [forbidden, setForbidden] = useState(false);
  const intentRef = useRef<{ signature: string; key: string } | null>(null);

  async function handleSubmit(values: AssetFormValues) {
    setSubmitting(true);
    setError(null);
    const input = {
      code: values.code,
      name: values.name,
      category: values.category,
      location: values.location || undefined,
      owner: values.owner || undefined,
    };
    const signature = JSON.stringify(input);
    if (!intentRef.current || intentRef.current.signature !== signature) {
      intentRef.current = { signature, key: newIdempotencyKey() };
    }
    try {
      const created = await assetApi.create(input, { idempotencyKey: intentRef.current.key });
      intentRef.current = null;
      navigate(`#/assets/${created.id}`);
    } catch (err) {
      if (isForbidden(err)) setForbidden(true);
      else setError(formatApiError(err, t.createAssetFailed));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <>
      <PageHeader
        title={t.createAsset}
        subtitle={t.createSubtitle}
        actions={<ActionButton variant="secondary" onClick={() => navigate('#/assets')}>{t.backToList}</ActionButton>}
      />
      <PageSection>
        {forbidden ? (
          <ErrorState title={t.forbiddenTitle} description={t.forbiddenCreate} locale={locale} />
        ) : (
          <AssetForm
            idPrefix="asset-create"
            locale={locale}
            submitLabel={t.createAssetSubmit}
            submitting={submitting}
            error={error}
            onSubmit={(values) => { void handleSubmit(values); }}
            onCancel={() => navigate('#/assets')}
          />
        )}
      </PageSection>
    </>
  );
}

type DetailState =
  | { kind: 'loading' }
  | { kind: 'ready'; asset: Asset }
  | { kind: 'forbidden' }
  | { kind: 'error'; error: unknown };

export function AssetDetailPage({ id, navigate, locale = 'zh-CN' }: { id: number; navigate: NavigateFn; locale?: AppLocale }) {
  const t = messagesFor(locale);
  const toast = useToast();
  const [state, setState] = useState<DetailState>({ kind: 'loading' });
  const [statusTarget, setStatusTarget] = useState<AssetStatus | ''>('');
  const [changing, setChanging] = useState(false);
  const [statusError, setStatusError] = useState<string | null>(null);
  const statusIntentRef = useRef<{ signature: string; key: string } | null>(null);

  const load = useCallback(() => {
    setState({ kind: 'loading' });
    setStatusError(null);
    assetApi.get(id)
      .then((asset) => {
        setState({ kind: 'ready', asset });
        setStatusTarget(NEXT_STATUSES[asset.status][0] ?? '');
      })
      .catch((error: unknown) => {
        if (isForbidden(error)) {
          setState({ kind: 'forbidden' });
          return;
        }
        setState({ kind: 'error', error });
      });
  }, [id]);

  useEffect(() => {
    load();
  }, [load]);

  async function handleStatusChange(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (state.kind !== 'ready' || !statusTarget) return;
    setChanging(true);
    setStatusError(null);
    const signature = `${state.asset.id}:${statusTarget}:${state.asset.version}`;
    if (!statusIntentRef.current || statusIntentRef.current.signature !== signature) {
      statusIntentRef.current = { signature, key: newIdempotencyKey() };
    }
    try {
      const updated = await assetApi.changeStatus(state.asset.id, statusTarget, state.asset.version, {
        idempotencyKey: statusIntentRef.current.key,
      });
      statusIntentRef.current = null;
      setState({ kind: 'ready', asset: updated });
      setStatusTarget(NEXT_STATUSES[updated.status][0] ?? '');
      toast.success(fillTemplate(t.statusUpdatedToast, { status: t.statuses[updated.status] }));
    } catch (err) {
      if (isForbidden(err)) {
        setState({ kind: 'forbidden' });
      } else {
        setStatusError(formatApiError(err, t.statusUpdateFailed));
      }
    } finally {
      setChanging(false);
    }
  }

  if (state.kind === 'loading') {
    return (
      <>
        <PageHeader title={t.detailTitle} actions={<ActionButton variant="secondary" onClick={() => navigate('#/assets')}>{t.backToList}</ActionButton>} />
        <PageSection><LoadingState text={t.detailLoading} locale={locale} /></PageSection>
      </>
    );
  }
  if (state.kind === 'forbidden') {
    return (
      <>
        <PageHeader title={t.detailTitle} actions={<ActionButton variant="secondary" onClick={() => navigate('#/assets')}>{t.backToList}</ActionButton>} />
        <PageSection><ErrorState title={t.forbiddenTitle} description={t.forbiddenDetail} locale={locale} /></PageSection>
      </>
    );
  }
  if (state.kind === 'error') {
    const missing = isNotFound(state.error);
    return (
      <>
        <PageHeader title={t.detailTitle} actions={<ActionButton variant="secondary" onClick={() => navigate('#/assets')}>{t.backToList}</ActionButton>} />
        <PageSection>
          <ErrorState
            title={missing ? t.notFoundTitle : t.loadDetailFailed}
            description={missing ? t.notFoundDescription : formatApiError(state.error, t.tryAgain)}
            onRetry={missing ? undefined : load}
            locale={locale}
          />
        </PageSection>
      </>
    );
  }

  const { asset } = state;
  const nextStatuses = NEXT_STATUSES[asset.status];

  return (
    <>
      <PageHeader
        title={asset.name}
        subtitle={fillTemplate(t.assetCodeSubtitle, { code: asset.code })}
        actions={(
          <>
            <ActionButton variant="secondary" onClick={() => navigate('#/assets')}>{t.backToList}</ActionButton>
            <ActionButton onClick={() => navigate(`#/assets/${asset.id}/edit`)}>{t.editAsset}</ActionButton>
          </>
        )}
      />
      <div className="asset-detail-columns">
        <DetailSection
          title={t.basicInfo}
          items={[
            { label: t.codeLabel, value: asset.code },
            { label: t.nameLabel, value: asset.name },
            { label: t.categoryLabel, value: asset.category },
            { label: t.locationLabel, value: asset.location || '—' },
            { label: t.ownerLabel, value: asset.owner || '—' },
            {
              label: t.currentStatus,
              value: <StatusBadge tone={STATUS_META[asset.status].tone}>{t.statuses[asset.status]}</StatusBadge>,
            },
            { label: t.version, value: 'v' + asset.version },
            { label: t.createdAt, value: formatDateTime(asset.createdAt) },
            { label: t.updatedAt, value: formatDateTime(asset.updatedAt) },
          ]}
        />
        <PageSection title={t.statusFlow}>
          {statusError ? <ErrorState title={t.statusUpdateFailed} description={statusError} locale={locale} /> : null}
          {nextStatuses.length === 0 ? (
            <Alert severity="info" sx={{ mb: 2 }}>{t.retiredInfo}</Alert>
          ) : (
            <form className="asset-status-form" onSubmit={(event) => { void handleStatusChange(event); }}>
              <Stack spacing={1}>
                <TextField
                  select
                  label={t.targetStatus}
                  id="asset-next-status"
                  value={statusTarget}
                  helperText={fillTemplate(t.currentStatusHelper, { status: t.statuses[asset.status] })}
                  onChange={(event) => setStatusTarget(event.target.value as AssetStatus)}
                >
                  {nextStatuses.map((status) => (
                    <MenuItem key={status} value={status}>{t.statuses[status]}</MenuItem>
                  ))}
                </TextField>
                <ActionButton type="submit" loading={changing}>{t.updateStatus}</ActionButton>
              </Stack>
            </form>
          )}
        </PageSection>
      </div>
    </>
  );
}

type EditState =
  | { kind: 'loading' }
  | { kind: 'ready'; asset: Asset }
  | { kind: 'forbidden' }
  | { kind: 'error'; error: unknown };

export function AssetEditPage({ id, navigate, locale = 'zh-CN' }: { id: number; navigate: NavigateFn; locale?: AppLocale }) {
  const t = messagesFor(locale);
  const [state, setState] = useState<EditState>({ kind: 'loading' });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(() => {
    setState({ kind: 'loading' });
    setError(null);
    assetApi.get(id)
      .then((asset) => setState({ kind: 'ready', asset }))
      .catch((err: unknown) => {
        if (isForbidden(err)) {
          setState({ kind: 'forbidden' });
          return;
        }
        setState({ kind: 'error', error: err });
      });
  }, [id]);

  useEffect(() => {
    load();
  }, [load]);

  async function handleSubmit(values: AssetFormValues) {
    if (state.kind !== 'ready') return;
    setSubmitting(true);
    setError(null);
    try {
      await assetApi.update(state.asset.id, {
        code: values.code,
        name: values.name,
        category: values.category,
        location: values.location || undefined,
        owner: values.owner || undefined,
        version: state.asset.version,
      });
      navigate(`#/assets/${state.asset.id}`);
    } catch (err) {
      if (isForbidden(err)) setState({ kind: 'forbidden' });
      else if (err instanceof ApiError && err.code === 100012) setError(t.staleConflict);
      else setError(formatApiError(err, t.saveAssetFailed));
    } finally {
      setSubmitting(false);
    }
  }

  if (state.kind === 'loading') {
    return (
      <>
        <PageHeader title={t.editAsset} actions={<ActionButton variant="secondary" onClick={() => navigate('#/assets')}>{t.backToList}</ActionButton>} />
        <PageSection><LoadingState text={t.editLoading} locale={locale} /></PageSection>
      </>
    );
  }
  if (state.kind === 'forbidden') {
    return (
      <>
        <PageHeader title={t.editAsset} actions={<ActionButton variant="secondary" onClick={() => navigate('#/assets')}>{t.backToList}</ActionButton>} />
        <PageSection><ErrorState title={t.forbiddenTitle} description={t.forbiddenEdit} locale={locale} /></PageSection>
      </>
    );
  }
  if (state.kind === 'error') {
    const missing = isNotFound(state.error);
    return (
      <>
        <PageHeader title={t.editAsset} actions={<ActionButton variant="secondary" onClick={() => navigate('#/assets')}>{t.backToList}</ActionButton>} />
        <PageSection>
          <ErrorState
            title={missing ? t.notFoundTitle : t.loadAssetFailed}
            description={missing ? t.notFoundDescription : formatApiError(state.error, t.tryAgain)}
            onRetry={missing ? undefined : load}
            locale={locale}
          />
        </PageSection>
      </>
    );
  }

  const initial = {
    code: state.asset.code,
    name: state.asset.name,
    category: state.asset.category,
    location: state.asset.location ?? '',
    owner: state.asset.owner ?? '',
  };

  return (
    <>
      <PageHeader
        title={t.editAsset}
        subtitle={fillTemplate(t.assetCodeSubtitle, { code: state.asset.code })}
        actions={<ActionButton variant="secondary" onClick={() => navigate(`#/assets/${state.asset.id}`)}>{t.backToDetail}</ActionButton>}
      />
      <PageSection>
        <AssetForm
          idPrefix="asset-edit"
          locale={locale}
          initial={initial}
          submitLabel={t.saveChanges}
          submitting={submitting}
          error={error}
          onSubmit={(values) => { void handleSubmit(values); }}
          onCancel={() => navigate(`#/assets/${state.asset.id}`)}
        />
      </PageSection>
    </>
  );
}

function Shell({
  locale,
  onToggleLocale,
  themeColor,
  onChangeThemeColor,
  onToggleTheme,
}: {
  locale: AppLocale;
  onToggleLocale: () => void;
  themeColor: ThemeColorKey;
  onChangeThemeColor: (next: ThemeColorKey) => void;
  onToggleTheme: () => void;
}) {
  const t = messagesFor(locale);
  const auth = useAuth();
  const [route, navigate] = useHashRoute('#/assets');

  const navigation = [{
    key: 'asset-domain',
    label: t.navDomain,
    children: [{ key: 'assets', label: t.navAssets, href: '#/assets' }],
  }];

  let content;
  if (route === '#/assets/new') {
    content = <AssetCreatePage navigate={navigate} locale={locale} />;
  } else {
    const editMatch = route.match(/^#\/assets\/(\d+)\/edit$/);
    const detailMatch = route.match(/^#\/assets\/(\d+)$/);
    if (editMatch) {
      content = <AssetEditPage id={Number(editMatch[1])} navigate={navigate} locale={locale} />;
    } else if (detailMatch) {
      content = <AssetDetailPage id={Number(detailMatch[1])} navigate={navigate} locale={locale} />;
    } else {
      content = <AssetListPage navigate={navigate} locale={locale} />;
    }
  }

  return (
    <AppShell
      brand={t.appTitle}
      navigation={navigation}
      activeKey="assets"
      user={auth.user}
      locale={locale}
      onNavigate={(item) => navigate(item.href || '#/assets')}
      onLogout={() => { void auth.logout().then(() => navigate('#/assets')); }}
      onToggleTheme={onToggleTheme}
      onToggleLocale={onToggleLocale}
      topbarActions={(
        <Select
          size="small"
          value={themeColor}
          onChange={(event) => onChangeThemeColor(event.target.value as ThemeColorKey)}
          inputProps={{ 'aria-label': t.themeColorLabel }}
          sx={{ minWidth: 112 }}
        >
          {MV_THEME_COLORS.map((preset) => (
            <MenuItem key={preset.key} value={preset.key}>{t.themeColors[preset.key]}</MenuItem>
          ))}
        </Select>
      )}
    >
      <RequirePermission
        permission="ROLE_ADMIN"
        fallback={(
          <PageContainer>
            <ErrorState
              title={t.forbiddenTitle}
              description={t.forbiddenRole}
              locale={locale}
            />
          </PageContainer>
        )}
      >
        <PageContainer>{content}</PageContainer>
      </RequirePermission>
    </AppShell>
  );
}

export default function App() {
  const [themePreference, setThemePreference] = useState<ThemeModePreference>(initialThemePreference);
  const [themeColor, setThemeColor] = useState<ThemeColorKey>(initialThemeColor);
  const [locale, setLocale] = useState<AppLocale>(initialLocale);
  const [systemDark, setSystemDark] = useState<boolean>(() => (
    typeof window !== 'undefined' && typeof window.matchMedia === 'function'
      ? window.matchMedia('(prefers-color-scheme: dark)').matches
      : false
  ));

  useEffect(() => {
    if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') return undefined;
    const media = window.matchMedia('(prefers-color-scheme: dark)');
    const onChange = (event: MediaQueryListEvent) => setSystemDark(event.matches);
    media.addEventListener?.('change', onChange);
    return () => media.removeEventListener?.('change', onChange);
  }, []);

  const resolvedMode = resolveMode(themePreference, systemDark);
  const theme = useMemo(
    () => createMvTheme(resolvedMode, { 'color.focus': resolveThemeColor(themeColor, resolvedMode) }),
    [resolvedMode, themeColor],
  );

  useEffect(() => { writeStored(APPEARANCE_STORAGE.themeMode, themePreference); }, [themePreference]);
  useEffect(() => { writeStored(APPEARANCE_STORAGE.themeColor, themeColor); }, [themeColor]);
  useEffect(() => { writeStored(APPEARANCE_STORAGE.locale, locale); }, [locale]);
  useEffect(() => {
    document.documentElement.dataset.theme = resolvedMode;
    document.documentElement.lang = locale;
  }, [resolvedMode, locale]);

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <ToastProvider locale={locale}>
        <AuthProvider api={adminApi}>
          <RequireAuth fallback={<LoginPage locale={locale} />}>
            <Shell
              locale={locale}
              onToggleLocale={() => setLocale((current) => (current === 'zh-CN' ? 'en-US' : 'zh-CN'))}
              themeColor={themeColor}
              onChangeThemeColor={setThemeColor}
              onToggleTheme={() => setThemePreference((current) => nextThemePreference(current))}
            />
          </RequireAuth>
        </AuthProvider>
      </ToastProvider>
    </ThemeProvider>
  );
}
