import type { ReactNode } from "react";

interface SectionPanelProps {
  title: string;
  description?: string;
  className?: string;
  children: ReactNode;
}

function SectionPanel({
  title,
  description,
  className = "",
  children,
}: SectionPanelProps) {
  const headingId = `panel-${title.toLowerCase().replace(/[^a-z0-9]+/g, "-")}`;

  return (
    <section
      className={`panel ${className}`.trim()}
      aria-labelledby={headingId}
    >
      <div className="panel-heading">
        <div>
          <h2 id={headingId}>{title}</h2>
          {description && <p className="panel-description">{description}</p>}
        </div>
      </div>
      {children}
    </section>
  );
}

export default SectionPanel;
