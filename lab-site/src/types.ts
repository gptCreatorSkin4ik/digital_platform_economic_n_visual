export type MetaPayload = {
  segments: string[];
  cohorts: string[];
  resource_types: string[];
};

export type PayloadMap<T> = Record<string, T>;

