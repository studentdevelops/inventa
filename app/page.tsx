import { redirect } from "next/navigation";

/** App Router entry. Redirects to the login or dashboard route
 *  depending on session state; the AuthProvider resolves that at
 *  runtime.
 */
export default function HomeShell() {
  redirect("/login");
}