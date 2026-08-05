import { useMutation, useQueryClient } from "@tanstack/react-query";
import { logout } from "../../api/auth.js";

export function useLogoutMutation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: logout,
    onSuccess: () => {
      queryClient.setQueryData(["currentUser"], null);
    },
  });
}
