import { useEffect, useRef, type MouseEvent, type RefObject } from "react";
import { StatusBadge } from "@/components/dashboard/status-badge";
import { formatExperimentDurationValue } from "@/lib/experiment-duration";
import type { Experiment } from "@/types/experiment";

export interface ExperimentDetailsProps {
  experiment: Experiment;
  onClose: () => void;
  returnFocusRef: RefObject<HTMLButtonElement | null>;
}

function formatDate(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? "Unavailable"
    : date.toLocaleString(undefined, {
        dateStyle: "medium",
        timeStyle: "short",
      });
}

export function ExperimentDetails({
  experiment,
  onClose,
  returnFocusRef,
}: ExperimentDetailsProps) {
  const closeButtonRef = useRef<HTMLButtonElement>(null);
  const dialogRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const returnFocusElement = returnFocusRef.current;
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    closeButtonRef.current?.focus();

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        event.preventDefault();
        onClose();
        return;
      }

      if (event.key !== "Tab") {
        return;
      }

      const dialog = dialogRef.current;
      if (!dialog) {
        return;
      }

      const focusableElements = Array.from(
        dialog.querySelectorAll<HTMLElement>(
          'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])',
        ),
      );
      const firstElement = focusableElements[0];
      const lastElement = focusableElements[focusableElements.length - 1];
      const activeIndex = focusableElements.findIndex(
        (element) => element === document.activeElement,
      );

      if (!firstElement || !lastElement || activeIndex === -1) {
        event.preventDefault();
        (event.shiftKey ? lastElement : firstElement)?.focus();
        return;
      }

      if (event.shiftKey && activeIndex === 0) {
        event.preventDefault();
        lastElement.focus();
      } else if (!event.shiftKey && activeIndex === focusableElements.length - 1) {
        event.preventDefault();
        firstElement.focus();
      }
    }

    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("keydown", handleKeyDown);
      document.body.style.overflow = previousOverflow;
      returnFocusElement?.focus();
    };
  }, [onClose, returnFocusRef]);

  function stopPropagation(event: MouseEvent<HTMLDivElement>) {
    event.stopPropagation();
  }

  return (
    <div className="details-backdrop" onMouseDown={onClose}>
      <div
        ref={dialogRef}
        className="details-panel"
        role="dialog"
        aria-modal="true"
        aria-labelledby="experiment-details-title"
        aria-describedby="experiment-details-description"
        onMouseDown={stopPropagation}
      >
        <div className="details-heading">
          <div>
            <p className="eyebrow">EXPERIMENT DETAILS</p>
            <h2 id="experiment-details-title">{experiment.name}</h2>
          </div>
          <button
            ref={closeButtonRef}
            type="button"
            onClick={onClose}
            aria-label="Close experiment details"
          >
            Close
          </button>
        </div>

        <p id="experiment-details-description" className="details-description">
          {experiment.description || "No description is available."}
        </p>

        <dl className="details-list">
          <div>
            <dt>Experiment ID</dt>
            <dd>{experiment.id}</dd>
          </div>
          <div>
            <dt>Status</dt>
            <dd>
              <StatusBadge status={experiment.status} />
            </dd>
          </div>
          <div>
            <dt>Created</dt>
            <dd>{formatDate(experiment.createdAt)}</dd>
          </div>
          <div>
            <dt>Duration</dt>
            <dd>
              {experiment.durationMs === null ||
              experiment.durationMs === undefined
                ? "Unavailable"
                : formatExperimentDurationValue(experiment.durationMs)}
            </dd>
          </div>
          <div>
            <dt>Model</dt>
            <dd>{experiment.model || "Unavailable"}</dd>
          </div>
          <div>
            <dt>Dataset</dt>
            <dd>{experiment.dataset || "Unavailable"}</dd>
          </div>
        </dl>
      </div>
    </div>
  );
}
