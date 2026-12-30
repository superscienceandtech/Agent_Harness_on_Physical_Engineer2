"use client";

import { useEffect, useRef, useState } from "react";

const navigation = [
  { name: "Overview", href: "#overview", mark: "01" },
  { name: "Tasks", href: "#tasks", mark: "02" },
  { name: "Runs & Progress", href: "#runs", mark: "03" },
  { name: "Evaluation", href: "#evaluation", mark: "04" },
  { name: "Failure Analysis", href: "#failures", mark: "05" },
  { name: "Artifacts", href: "#artifacts", mark: "06" },
  { name: "Verification", href: "#verification", mark: "07" },
];

type SectionVisibility = {
  isVisible: boolean;
  top: number;
};

export function ActiveSectionNav() {
  const [activeSection, setActiveSection] = useState("overview");
  const navigatedSection = useRef<string | null>(null);

  useEffect(() => {
    const sections = navigation
      .map((item) => document.querySelector(item.href))
      .filter((section): section is Element => section !== null);

    const sectionVisibility = new Map<Element, SectionVisibility>(
      sections.map((section) => [
        section,
        { isVisible: false, top: 0 },
      ]),
    );

    let observer: IntersectionObserver | undefined;
    let observerInset: number | undefined;
    let scrollFrame = 0;

    const getActivationInset = () =>
      Math.min(100, Math.round(window.innerHeight * 0.1));

    const updateActiveSection = () => {
      const inset = getActivationInset();
      const visibleBottom = window.innerHeight - inset;

      sections.forEach((section) => {
        const bounds = section.getBoundingClientRect();

        const overviewHasScrolledPastTop =
          section.id === "overview" && bounds.top < 0;

        sectionVisibility.set(section, {
          isVisible:
            !overviewHasScrolledPastTop &&
            bounds.bottom > inset &&
            bounds.top < visibleBottom,
          top: bounds.top,
        });
      });

      const navigatedTarget = navigatedSection.current
        ? document.getElementById(navigatedSection.current)
        : null;

      if (navigatedTarget) {
        const bounds = navigatedTarget.getBoundingClientRect();

        const targetCanBeTracked =
          bounds.height <= window.innerHeight;

        const targetIsVisible =
          bounds.bottom > inset &&
          bounds.top < visibleBottom;

        const targetIsStillApproaching =
          bounds.top >= visibleBottom;

        if (
          targetCanBeTracked &&
          (targetIsVisible || targetIsStillApproaching)
        ) {
          return;
        }

        navigatedSection.current = null;
      }

      const visibleCandidate = sections.reduce<Element | null>(
        (candidate, section) => {
          const visibility = sectionVisibility.get(section);

          if (!visibility?.isVisible) {
            return candidate;
          }

          if (!candidate) {
            return section;
          }

          const candidateVisibility =
            sectionVisibility.get(candidate);

          return candidateVisibility &&
            Math.abs(visibility.top - inset) <
              Math.abs(candidateVisibility.top - inset)
            ? section
            : candidate;
        },
        null,
      );

      const finalSection = sections[sections.length - 1];

      const finalVisibility = finalSection
        ? sectionVisibility.get(finalSection)
        : null;

      const documentHeight =
        document.documentElement.scrollHeight;

      const atDocumentEnd =
        documentHeight > window.innerHeight &&
        window.scrollY + window.innerHeight >= documentHeight - 2;

      const nearestCandidate =
        visibleCandidate ??
        sections
          .filter(
            (section) =>
              section.id !== "overview" ||
              section.getBoundingClientRect().top >= -inset,
          )
          .reduce<Element | null>((candidate, section) => {
            const sectionBounds = section.getBoundingClientRect();
            const candidateBounds =
              candidate?.getBoundingClientRect();

            const sectionDistance = Math.max(
              sectionBounds.top - inset,
              inset - sectionBounds.bottom,
              0,
            );

            const candidateDistance = candidateBounds
              ? Math.max(
                  candidateBounds.top - inset,
                  inset - candidateBounds.bottom,
                  0,
                )
              : Number.POSITIVE_INFINITY;

            return sectionDistance < candidateDistance
              ? section
              : candidate;
          }, null);

      const activeCandidate =
        atDocumentEnd && finalVisibility?.isVisible
          ? finalSection
          : nearestCandidate;

      if (activeCandidate) {
        setActiveSection((current) =>
          current === activeCandidate.id
            ? current
            : activeCandidate.id,
        );
      }
    };

    const observeSections = () => {
      const inset = getActivationInset();

      if (observer && observerInset === inset) {
        updateActiveSection();
        return;
      }

      observer?.disconnect();
      observerInset = inset;

      observer = new IntersectionObserver(
        () => updateActiveSection(),
        {
          rootMargin:
            "-" + inset + "px 0px -" + inset + "px 0px",
          threshold: [0, 0.25, 0.5, 0.75, 1],
        },
      );

      sections.forEach((section) => observer?.observe(section));

      updateActiveSection();
    };

    const scheduleActiveSectionUpdate = () => {
      if (scrollFrame) return;

      scrollFrame = window.requestAnimationFrame(() => {
        scrollFrame = 0;
        updateActiveSection();
      });
    };

    observeSections();

    window.addEventListener("resize", observeSections);

    window.addEventListener(
      "scroll",
      scheduleActiveSectionUpdate,
      { passive: true },
    );

    return () => {
      window.removeEventListener("resize", observeSections);

      window.removeEventListener(
        "scroll",
        scheduleActiveSectionUpdate,
      );

      if (scrollFrame) {
        window.cancelAnimationFrame(scrollFrame);
      }

      observer?.disconnect();
    };
  }, []);

  return (
    <nav
      className="primary-nav"
      aria-label="Primary navigation"
    >
      {navigation.map((item) => {
        const isActive =
          activeSection === item.href.slice(1);

        return (
          <a
            key={item.href}
            href={item.href}
            className={
              "nav-link" + (isActive ? " is-active" : "")
            }
            aria-current={
              isActive ? "location" : undefined
            }
            onClick={() => {
              const sectionId = item.href.slice(1);

              navigatedSection.current = sectionId;
              setActiveSection(sectionId);
            }}
          >
            <span className="nav-index">{item.mark}</span>
            <span>{item.name}</span>
          </a>
        );
      })}
    </nav>
  );
}

export default ActiveSectionNav;
