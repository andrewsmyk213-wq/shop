import { useQuery } from "@tanstack/react-query";
import { fetchCurrentUser } from "../../api/users.js";

export function useCurrentUser() {
  return useQuery({
    queryKey: ["currentUser"],
    queryFn: fetchCurrentUser,
    staleTime: 5 * 60 * 1000,
  });
}
