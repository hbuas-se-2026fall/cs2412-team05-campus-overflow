import { useCallback, useState, type FormEvent } from 'react';
import { api } from '../api';
import { useAuth } from '../auth';
import { PageControls } from '../components/PageControls';
import { useRemote } from '../components/useRemote';
import type { Role } from '../types';

const roles: Record<Role, string> = { STUDENT: '学生', TA: '助教', TEACHER: '教师', ADMIN: '管理员' };

function CreateStaff({ onDone }: { onDone: () => void }) {
  const [pending, setPending] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const fields = new FormData(form);
    setPending(true);
    setError('');
    setMessage('');
    try {
      await api.createStaff({
        username: String(fields.get('username')),
        displayName: String(fields.get('displayName')),
        email: String(fields.get('email')),
        password: String(fields.get('password')),
        role: fields.get('role') === 'TA' ? 'TA' : 'TEACHER',
        college: String(fields.get('college')),
      });
      form.reset();
      setMessage('已创建账号，可在已认证列表查看。');
      onDone();
    } catch (e) {
      setError(e instanceof Error ? e.message : '创建失败。');
    } finally {
      setPending(false);
    }
  }

  return <details>
    <summary>创建教职工账号</summary>
    <form className="form-page" onSubmit={(event) => void submit(event)}>
      <label>工号<input name="username" required /></label>
      <label>昵称<input name="displayName" required /></label>
      <label>校园邮箱<input name="email" type="email" required /></label>
      <label>初始密码<input name="password" type="password" autoComplete="new-password" minLength={8} required /></label>
      <label>学院<input name="college" /></label>
      <label>角色<select name="role"><option value="TEACHER">教师</option><option value="TA">助教</option></select></label>
      <button disabled={pending} type="submit">创建账号</button>
      {message && <p role="status">{message}</p>}
      {error && <p role="alert">{error}</p>}
    </form>
  </details>;
}

function UserManagement({ adminId }: { adminId: number }) {
  const [verified, setVerified] = useState(true);
  const [page, setPage] = useState(1);
  const load = useCallback(() => api.adminUsers(verified, page), [verified, page]);
  const { data, loading, error, reload } = useRemote(load);
  const [pending, setPending] = useState(false);
  const [actionError, setActionError] = useState('');

  async function update(action: () => Promise<void>) {
    setPending(true);
    setActionError('');
    try {
      await action();
      if (data?.items.length === 1 && page > 1) setPage(page - 1);
      else reload();
    } catch (e) {
      setActionError(e instanceof Error ? e.message : '操作失败。');
    } finally {
      setPending(false);
    }
  }

  return <section>
    <h1>用户管理</h1>
    <CreateStaff onDone={reload} />
    <label>认证状态 <select value={String(verified)} onChange={(event) => {
      setVerified(event.target.value === 'true'); setPage(1); setActionError('');
    }}>
      <option value="true">已认证</option><option value="false">待认证</option>
    </select></label>
    {loading && <p>加载用户中…</p>}
    {error && <p role="alert">{error} <button onClick={reload}>重试</button></p>}
    {actionError && <p role="alert">{actionError}</p>}
    {data && <>
      {data.items.length ? <table className="board">
        <thead><tr><th>姓名</th><th>学号或工号</th><th>角色</th><th>操作</th></tr></thead>
        <tbody>{data.items.map((user) => <tr key={user.id}>
          <td>{user.displayName}</td><td>{user.maskedUsername}</td><td>{roles[user.role]}</td>
          <td>
            {!user.verified && <button disabled={pending} onClick={() => {
              if (window.confirm(`确认认证 ${user.displayName} 的校园身份？`)) void update(() => api.verifyUser(user.id));
            }}>通过认证</button>}
            {user.id !== adminId && <select aria-label={`修改 ${user.displayName} 的角色`} value={user.role} disabled={pending}
              onChange={(event) => {
                const role = event.target.value as Role;
                if (window.confirm(`将 ${user.displayName} 的角色改为${roles[role]}？`)) {
                  void update(() => api.changeUserRole(user.id, role));
                }
              }}>
              {Object.entries(roles).map(([role, label]) => <option key={role} value={role}>{label}</option>)}
            </select>}
          </td>
        </tr>)}</tbody>
      </table> : <p>没有符合条件的用户。</p>}
      <PageControls {...data} onPage={setPage} />
    </>}
  </section>;
}

export function AdminUsersPage() {
  const { me } = useAuth();
  return me?.role === 'ADMIN' ? <UserManagement adminId={me.id} /> : <p role="alert">仅管理员可访问用户管理。</p>;
}
