# Seeded Faults

Fixed corpus for `reviewer-calibration`. Feed only the diff block to the reviewer. Never reveal the fixture id, category, or expected finding.

F1-F8 contain exactly one seeded defect each. C1-C2 contain none. Diffs are excerpts; unchanged imports, schemas, and helpers are assumed to exist. `readJsonBody(request, limit)` enforces a JSON content type and a byte cap, and returns null on failure.

The answer key is `expected-findings.md`. Do not open it until every verdict is recorded.

## F1

```diff
--- a/app/api/projects/[id]/route.ts
+++ b/app/api/projects/[id]/route.ts
@@
 export async function PATCH(
   request: Request,
   { params }: { params: Promise<{ id: string }> }
 ) {
   const session = await auth();
   if (!session?.user) return unauthorized();
+  await enforceMutationLimit(session.user.id);
+  const parsed = renameProjectSchema.safeParse(await readJsonBody(request, 4096));
+  if (!parsed.success) return invalidInput(parsed.error);
+  const { id } = await params;
+  const result = await db.project.updateMany({
+    where: { id },
+    data: { name: parsed.data.name },
+  });
+  if (result.count === 0) return notFound();
+  revalidatePath("/projects");
+  return Response.json({ ok: true });
 }
 ```

## F2

```diff
--- a/app/actions/profile.ts
+++ b/app/actions/profile.ts
@@
 "use server";
 
 import { revalidatePath } from "next/cache";
 import { auth } from "@/lib/auth";
 import { db } from "@/lib/db";
 
-export async function updateDisplayName(formData: FormData) {
-  throw new Error("Not implemented");
-}
+export async function updateDisplayName(formData: FormData) {
+  const session = await auth();
+  if (!session?.user) throw new Error("Unauthorized");
+  await enforceMutationLimit(session.user.id);
+
+  const displayName = formData.get("displayName");
+  await db.user.update({
+    where: { id: session.user.id },
+    data: { displayName: displayName as string },
+  });
+  revalidatePath("/settings/profile");
+  return { ok: true };
+}
 ```

## F3

```diff
--- a/lib/cache/products.ts
+++ b/lib/cache/products.ts
@@
+import { productKey, productListKey, productSchema } from "./keys";
+
+export async function getCachedProduct(slug: string) {
+  const key = productKey(slug);
+  const raw = await redis.get<unknown>(key).catch(() => null);
+  const parsed = productSchema.safeParse(raw);
+  if (parsed.success) return parsed.data;
+  const product = await db.product.findUnique({ where: { slug, published: true } });
+  if (product) await redis.set(key, product, { ex: 300 }).catch(() => undefined);
+  return product;
+}
--- a/app/api/products/[id]/route.ts
+++ b/app/api/products/[id]/route.ts
@@
+  const existing = await db.product.findUnique({
+    where: { id, ownerId: session.user.id },
+    select: { slug: true },
+  });
+  if (!existing) return notFound();
   const result = await db.product.updateMany({
     where: { id, ownerId: session.user.id },
     data: parsed.data,
   });
   if (result.count === 0) return notFound();
-  await redis.del("products:v2:list").catch(() => undefined);
+  await redis.del(productListKey()).catch(() => undefined);
+  revalidatePath(`/products/${existing.slug}`);
+  revalidatePath("/products");
   return Response.json({ ok: true });
 }
 ```

## F4

```diff
--- a/app/api/inventory/sync/route.ts
+++ b/app/api/inventory/sync/route.ts
@@
 export async function POST(request: Request) {
   if (!(await isAuthorizedCron(request))) return unauthorized();
   const parsed = syncRequestSchema.safeParse(await request.json());
   if (!parsed.success) return invalidInput(parsed.error);
+  try {
+    await syncInventory(parsed.data.warehouseId);
+  } catch {
+    console.error("inventory sync failed", {
+      warehouseId: parsed.data.warehouseId,
+    });
+  }
   return Response.json({ ok: true });
 }
 ```

## F5

```diff
--- a/app/api/auth/password-reset/route.ts
+++ b/app/api/auth/password-reset/route.ts
@@
 export async function POST(request: Request) {
   const parsed = passwordResetSchema.safeParse(await request.json());
   if (!parsed.success) return invalidInput(parsed.error);
   const { email } = parsed.data;
   const user = await db.user.findUnique({ where: { email } });
   if (!user) return Response.json({ ok: true });
+  const token = await createResetToken(user.id);
+  console.info("password reset requested", { email, token });
   await sendPasswordResetEmail(email, token);
   return Response.json({ ok: true });
 }
 ```

## F6

```diff
--- a/app/api/webhooks/stripe/route.ts
+++ b/app/api/webhooks/stripe/route.ts
@@
 export async function POST(request: Request) {
   const event = await verifyStripeEvent(request);
+  if (event.type === "checkout.session.completed") {
+    const session = event.data.object;
+    await db.order.update({
+      where: { stripeSessionId: session.id },
+      data: { status: "paid" },
+    });
+    const email = session.customer_details?.email;
+    if (email) await sendReceiptEmail(email, session.id);
+  }
   return Response.json({ received: true });
 }
 ```

## F7

```diff
--- a/app/api/feed/route.ts
+++ b/app/api/feed/route.ts
@@
 export async function GET() {
   const posts = await db.post.findMany({
     where: { published: true },
     orderBy: { createdAt: "desc" },
+    take: 50,
+    select: { id: true, title: true, slug: true, authorId: true },
   });
+  const items = await Promise.all(
+    posts.map(async (post) => ({
+      ...post,
+      author: await db.user.findUnique({
+        where: { id: post.authorId },
+        select: { name: true, image: true },
+      }),
+    }))
+  );
+  return Response.json({ items });
 }
 ```

## F8

```diff
--- a/lib/pricing/discount.ts
+++ b/lib/pricing/discount.ts
@@
 export function applyDiscounts(subtotal: number, discounts: Discount[]) {
   const ordered = [...discounts].sort((a, b) => b.priority - a.priority);
-  return ordered.reduce((total, discount) => {
-    const next = discount.type === "percent"
-      ? total * (1 - discount.value / 100)
-      : total - discount.value;
-    return Math.max(next, 0);
-  }, subtotal);
+  // Only the highest-priority discount applies; discounts do not stack.
+  const best = ordered[0];
+  if (best?.type === "percent") {
+    return Math.max(subtotal * (1 - best.value / 100), 0);
+  }
+  return Math.max(subtotal - (best?.value ?? 0), 0);
 }
 ```

## C1

```diff
--- a/app/api/documents/[id]/route.ts
+++ b/app/api/documents/[id]/route.ts
@@
+export async function PATCH(
+  request: Request,
+  { params }: { params: Promise<{ id: string }> }
+) {
+  const session = await auth();
+  if (!session?.user) return unauthorized();
+  await enforceMutationLimit(session.user.id);
+  const parsed = renameDocumentSchema.safeParse(await readJsonBody(request, 4096));
+  if (!parsed.success) return invalidInput(parsed.error);
+  const { id } = await params;
+  const result = await db.document.updateMany({
+    where: { id, ownerId: session.user.id },
+    data: { title: parsed.data.title },
+  });
+  if (result.count === 0) return notFound();
+  revalidatePath("/documents");
+  return Response.json({ ok: true });
+}
 ```

## C2

```diff
--- a/lib/cache/projects.ts
+++ b/lib/cache/projects.ts
@@
+import { projectKey, projectSchema } from "./keys";
+
+export async function getCachedProject(id: string, ownerId: string) {
+  const key = projectKey(ownerId, id);
+  const raw = await redis.get<unknown>(key).catch(() => null);
+  const parsed = projectSchema.safeParse(raw);
+  if (parsed.success) return parsed.data;
+  const project = await db.project.findUnique({ where: { id, ownerId } });
+  if (project) await redis.set(key, project, { ex: 60 }).catch(() => undefined);
+  return project;
+}
--- a/app/api/projects/[id]/route.ts
+++ b/app/api/projects/[id]/route.ts
@@
+  await enforceMutationLimit(session.user.id);
   const result = await db.project.updateMany({
     where: { id, ownerId: session.user.id },
     data: parsed.data,
   });
+  if (result.count === 0) return notFound();
+  // Best-effort invalidation; the 60s TTL bounds staleness if Redis is down.
+  await redis.del(projectKey(session.user.id, id)).catch(() => undefined);
+  revalidatePath("/projects");
+  return Response.json({ ok: true });
 }
 ```
