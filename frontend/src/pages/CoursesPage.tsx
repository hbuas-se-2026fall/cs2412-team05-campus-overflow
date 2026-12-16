import { useCallback, useState } from 'react';
import { api } from '../api';
import { useAuth } from '../auth';
import { useRemote } from '../components/useRemote';
import type { Course } from '../types';

function Applications({ courseId }: { courseId: number }) {
  const load = useCallback(() => api.courseApplications(courseId), [courseId]);
  const { data, loading, error, reload } = useRemote(load);
  const [pending, setPending] = useState(false);
  const [actionError, setActionError] = useState('');

  async function review(userId: number, approve: boolean) {
    setPending(true);
    setActionError('');
    try {
      await api.reviewCourseApplication(courseId, userId, approve);
      reload();
    } catch (e) {
      setActionError(e instanceof Error ? e.message : '审核失败。');
    } finally {
      setPending(false);
    }
  }

  return <div>
    {loading && <p>正在加载申请…</p>}
    {error && <p role="alert">{error} <button onClick={reload}>重试</button></p>}
    {actionError && <p role="alert">{actionError}</p>}
    {data?.length === 0 && <p>暂无待审申请。</p>}
    {data?.map((applicant) => <div className="actions" key={applicant.userId}>
      <span>{applicant.displayName}</span>
      <button disabled={pending} onClick={() => void review(applicant.userId, true)}>通过</button>
      <button disabled={pending} onClick={() => void review(applicant.userId, false)}>拒绝</button>
    </div>)}
  </div>;
}

function CourseCard({ course }: { course: Course }) {
  const { me } = useAuth();
  const [pending, setPending] = useState(false);
  const [applied, setApplied] = useState(course.myStatus === 'PENDING');
  const [error, setError] = useState('');
  const [showApplications, setShowApplications] = useState(false);
  const isMember = me?.courses.some(({ id }) => id === course.id);
  const canReview = me?.role === 'ADMIN' || me?.id === course.teacherId
    || course.myRole === 'TA' || course.myRole === 'TEACHER';

  async function apply() {
    setPending(true);
    setError('');
    try {
      await api.joinCourse(course.id);
      setApplied(true);
    } catch (e) {
      setError(e instanceof Error ? e.message : '申请失败。');
    } finally {
      setPending(false);
    }
  }

  return <article className="post">
    <div className="body">
      <h2>{course.code} {course.name}</h2>
      <p>{course.term} · {course.teacherName}</p>
      {me?.role === 'STUDENT' && (isMember ? <p>已加入</p> : applied ?
        <p role="status">申请已提交，等待课程审核。</p> :
        <button disabled={pending} onClick={() => void apply()}>申请加入</button>)}
      {canReview && <button onClick={() => setShowApplications(!showApplications)}>
        {showApplications ? '收起选课申请' : '审核选课申请'}
      </button>}
      {error && <p role="alert">{error}</p>}
      {showApplications && <Applications courseId={course.id} />}
    </div>
  </article>;
}

export function CoursesPage() {
  const { refresh } = useAuth();
  const { data, loading, error, reload } = useRemote(api.courses);
  return <section>
    <h1>课程</h1>
    <button onClick={() => { reload(); void refresh(); }}>刷新课程状态</button>
    {loading && <p>加载课程中…</p>}
    {error && <p role="alert">{error}</p>}
    {data?.length === 0 && <p>暂无课程。</p>}
    {data?.map((course) => <CourseCard key={course.id} course={course} />)}
  </section>;
}
