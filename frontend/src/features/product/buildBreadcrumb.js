export function buildBreadcrumb(categories, categoryId) {
  if (!categories) return [];

  for (const top of categories) {
    if (top.id === categoryId) return [top];
    for (const sub of top.children) {
      if (sub.id === categoryId) return [top, sub];
    }
  }
  return [];
}
