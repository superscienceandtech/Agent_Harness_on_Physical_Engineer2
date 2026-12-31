export interface SearchInputProps {
  id: string;
  label: string;
  value: string;
  placeholder?: string;
  onChange: (value: string) => void;
}

export function SearchInput({
  id,
  label,
  value,
  placeholder = "Search",
  onChange,
}: SearchInputProps) {
  return (
    <div className="search-field">
      <label htmlFor={id}>{label}</label>
      <div className="search-control">
        <input
          id={id}
          type="search"
          value={value}
          placeholder={placeholder}
          onChange={(event) => onChange(event.currentTarget.value)}
        />
        {value ? (
          <button
            type="button"
            onClick={() => onChange("")}
            aria-label={`Clear ${label.toLowerCase()}`}
          >
            Clear
          </button>
        ) : null}
      </div>
    </div>
  );
}
