import { useEffect, useState } from "react";

export function useJsonPayload<T>(relativePath: string) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    const url = `${import.meta.env.BASE_URL}${relativePath}`.replace(/([^:]\/)\/+/g, "$1");
    fetch(url)
      .then(async (response) => {
        if (!response.ok) {
          throw new Error(`Failed to load ${relativePath}`);
        }
        return response.json() as Promise<T>;
      })
      .then((payload) => {
        if (active) {
          setData(payload);
        }
      })
      .catch((reason: Error) => {
        if (active) {
          setError(reason.message);
        }
      });

    return () => {
      active = false;
    };
  }, [relativePath]);

  return { data, error };
}
