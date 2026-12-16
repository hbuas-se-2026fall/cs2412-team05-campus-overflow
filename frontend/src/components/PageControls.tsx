export function PageControls({ page, size, total, onPage }: {
  page: number; size: number; total: number; onPage: (page: number) => void;
}) {
  const last = Math.max(1, Math.ceil(total / size));
  return (
    <div className="actions">
      <button disabled={page <= 1} onClick={() => onPage(page - 1)}>上一页</button>
      <span>第 {page} / {last} 页</span>
      <button disabled={page >= last} onClick={() => onPage(page + 1)}>下一页</button>
    </div>
  );
}
