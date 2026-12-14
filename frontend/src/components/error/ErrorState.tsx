import { ErrorStateProps } from "@/types/base";
import { CommonMessage } from "@/constants/messages";
import { Button, Card } from "@/features/ui";

import "@/styles/components/error/_error-state.scss";

export default function ErrorState({
  title,
  message,
  retryLabel = CommonMessage.TRY_AGAIN,
  onRetry,
}: ErrorStateProps) {
  return (
    <main className="error-page" aria-labelledby="error-title">
      <Card className="error-page-card ui-card--square">
        <h1 id="error-title">{title}</h1>

        <p>{message}</p>

        {onRetry && (
          <Button type="button" variant="primary" onClick={onRetry}>
            {retryLabel}
          </Button>
        )}
      </Card>
    </main>
  );
}
