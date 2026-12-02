import { Suspense } from "react";

import CVAuth from "@/components/cv/CVAuth";
import Loader from "@/components/ui/Loader";

export default function CVPage() {
  return (
    <Suspense fallback={<Loader text="Loading..." />}>
      <CVAuth />
    </Suspense>
  );
}
