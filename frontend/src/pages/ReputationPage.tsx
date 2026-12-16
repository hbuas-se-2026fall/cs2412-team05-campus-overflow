import { useCallback, useState } from 'react';
import { api } from '../api';
import { useAuth } from '../auth';
import { useRemote } from '../components/useRemote';
import { PageControls } from '../components/PageControls';

export function ReputationPage() {
  const userId = useAuth().me?.id;
  const [page, setPage] = useState(1);
  const loadProfile = useCallback(() => api.reputation(userId!), [userId]);
  const loadLedger = useCallback(() => api.reputationLedger(userId!, page), [userId, page]);
  const profile = useRemote(loadProfile);
  const ledger = useRemote(loadLedger);

  return (
    <section>
      <h1>我的声誉</h1>
      {profile.loading && <p>正在加载声誉档案…</p>}
      {profile.error && <p role="alert">{profile.error} <button onClick={profile.reload}>重试</button></p>}
      {profile.data && <>
        <p>声誉 {profile.data.reputation} · 可用积分 {profile.data.availablePoints ?? '—'} · 冻结积分 {profile.data.frozenPoints ?? '—'}</p>
        <p>徽章 {profile.data.badges.map((badge) => badge.name).join('、') || '暂无'}</p>
      </>}
      <h2>声誉流水</h2>
      {ledger.loading && <p>正在加载流水…</p>}
      {ledger.error && <p role="alert">{ledger.error} <button onClick={ledger.reload}>重试</button></p>}
      {ledger.data && <>
        {ledger.data.items.length ? <table className="board">
          <thead><tr><th>时间</th><th>原因</th><th>变动</th></tr></thead>
          <tbody>{ledger.data.items.map((entry) => (
            <tr key={entry.id}><td>{new Date(entry.createdAt).toLocaleString('zh-CN')}</td>
              <td>{entry.reasonLabel}</td><td>{entry.delta > 0 ? '+' : ''}{entry.delta}</td></tr>
          ))}</tbody>
        </table> : <p>暂无流水。</p>}
        <PageControls {...ledger.data} onPage={setPage} />
      </>}
    </section>
  );
}
