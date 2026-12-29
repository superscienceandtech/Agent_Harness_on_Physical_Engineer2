import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import {
  DataTable,
  type DataTableColumn,
} from "@/components/dashboard/data-table";

interface TestRow {
  id: string;
  name: string;
  score: number;
}

const rows: readonly TestRow[] = [
  { id: "R-3", name: "Gamma", score: 3 },
  { id: "R-1", name: "Alpha", score: 1 },
  { id: "R-2", name: "Beta", score: 2 },
];

const columns: readonly DataTableColumn<TestRow>[] = [
  {
    id: "id",
    header: "ID",
    accessor: (row) => row.id,
    sortable: true,
  },
  {
    id: "name",
    header: "Name",
    accessor: (row) => row.name,
    sortable: true,
  },
  {
    id: "score",
    header: "Score",
    accessor: (row) => row.score,
    sortable: true,
  },
];

describe("DataTable", () => {
  it("sorts columns and paginates records", async () => {
    const user = userEvent.setup();
    render(
      <DataTable
        columns={columns}
        data={rows}
        getRowKey={(row) => row.id}
        pageSize={2}
      />,
    );

    const table = screen.getByRole("table");
    await user.click(
      within(table).getByRole("button", { name: "Sort by Name" }),
    );

    expect(
      within(table).getByRole("columnheader", { name: /Name/ }),
    ).toHaveAttribute("aria-sort", "ascending");

    const firstDataRow = within(table).getAllByRole("row")[1];
    expect(firstDataRow).toHaveTextContent("Alpha");

    await user.click(
      within(table).getByRole("button", { name: "Sort by Name" }),
    );
    expect(
      within(table).getByRole("columnheader", { name: /Name/ }),
    ).toHaveAttribute("aria-sort", "descending");

    expect(screen.getByText("Page 1 of 2")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Next page" }));
    expect(screen.getByText("Page 2 of 2")).toBeInTheDocument();
    expect(screen.getByText("Alpha")).toBeInTheDocument();
  });

  it("renders a helpful empty state and action", () => {
    render(
      <DataTable
        columns={columns}
        data={[]}
        getRowKey={(row) => row.id}
        emptyTitle="Nothing here"
        emptyMessage="Change the filters."
        emptyAction={<button type="button">Reset</button>}
      />,
    );

    expect(screen.getByText("Nothing here")).toBeInTheDocument();
    expect(screen.getByText("Change the filters.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Reset" })).toBeInTheDocument();
  });

  it("keeps unavailable values last in both sort directions", async () => {
    const user = userEvent.setup();
    interface NullableRow {
      id: string;
      value: number | null;
    }
    const nullableRows: readonly NullableRow[] = [
      { id: "null", value: null },
      { id: "one", value: 1 },
      { id: "two", value: 2 },
    ];
    const nullableColumns: readonly DataTableColumn<NullableRow>[] = [
      {
        id: "value",
        header: "Value",
        accessor: (row) => row.value,
        sortable: true,
      },
    ];

    render(
      <DataTable
        columns={nullableColumns}
        data={nullableRows}
        getRowKey={(row) => row.id}
      />,
    );

    const table = screen.getByRole("table");
    const sortButton = within(table).getByRole("button", {
      name: "Sort by Value",
    });

    await user.click(sortButton);
    expect(within(table).getAllByRole("row")[3]).toHaveTextContent(
      "Unavailable",
    );

    await user.click(sortButton);
    expect(within(table).getAllByRole("row")[3]).toHaveTextContent(
      "Unavailable",
    );
  });

  it("resets pagination when data shrinks, grows, or page size changes", async () => {
    const user = userEvent.setup();
    const shrinkRows = rows.slice(0, 1);
    const growRows = [
      ...rows,
      { id: "R-4", name: "Delta", score: 4 },
      { id: "R-5", name: "Epsilon", score: 5 },
    ];

    const { rerender } = render(
      <DataTable
        columns={columns}
        data={growRows}
        getRowKey={(row) => row.id}
        pageSize={2}
      />,
    );

    await user.click(screen.getByRole("button", { name: "Next page" }));
    await user.click(screen.getByRole("button", { name: "Next page" }));
    expect(screen.getByText("Page 3 of 3")).toBeInTheDocument();

    rerender(
      <DataTable
        columns={columns}
        data={shrinkRows}
        getRowKey={(row) => row.id}
        pageSize={2}
      />,
    );
    expect(screen.getByText("Page 1 of 1")).toBeInTheDocument();

    rerender(
      <DataTable
        columns={columns}
        data={growRows}
        getRowKey={(row) => row.id}
        pageSize={2}
      />,
    );
    expect(screen.getByText("Page 1 of 3")).toBeInTheDocument();

    rerender(
      <DataTable
        columns={columns}
        data={growRows}
        getRowKey={(row) => row.id}
        pageSize={1}
      />,
    );
    expect(screen.getByText("Page 1 of 5")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "Next page" }));
    expect(screen.getByText("Page 2 of 5")).toBeInTheDocument();
  });
});
