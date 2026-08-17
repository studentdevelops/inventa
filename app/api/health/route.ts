/** ARCHITECTURE NOTE: SKELETON.
 *  BFF: any minimal server-side proxy the frontend needs.
 *  Most API calls go directly to FastAPI via the rewrite
 *  configured in `next.config.ts`. BFF routes here exist only
 *  for cases where the browser cannot call the API directly.
 */
export const runtime = "nodejs";

export async function GET() {
  return new Response(null, { status: 204 });
}
