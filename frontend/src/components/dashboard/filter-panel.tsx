export interface FilterOption<T extends string> {
  value: T;
  label: string;
}

export interface FilterPanelProps<T extends string> {
  id: string;
  label: string;
  value: T;
  options: readonly FilterOption<T>[];
  clearValue: T;
  onChange: (value: T) => void;
  onClear?: () => void;
}

export function FilterPanel<T extends string>({
  id,
  label,
  value,
  options,
  clearValue,
  onChange,
  onClear,
}: FilterPanelProps<T>) {
  const canClear = value !== clearValue;

  return (
    <div className="filter-panel">
      <label htmlFor={id}>{label}</label>
      <div className="filter-control">
        <select
          id={id}
          value={value}
          onChange={(event) => onChange(event.currentTarget.value as T)}
        >
          {options.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
        {onClear ? (
          <button
            type="button"
            onClick={onClear}
            disabled={!canClear}
            aria-label={`Clear ${label.toLowerCase()}`}
          >
            Clear
          </button>
        ) : null}
      </div>
    </div>
  );
}
