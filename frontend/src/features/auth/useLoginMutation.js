import { useMutation, useQueryClient } from "@tanstack/react-query";
import { login } from "../../api/auth.js";
import { mergeGuestCartOnAuth } from "../cart/mergeGuestCartOnAuth.js";

export function useLoginMutation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: login,
    onSuccess: async (user) => {
      queryClient.setQueryData(["currentUser"], user);
      await mergeGuestCartOnAuth(queryClient);
    },
  });
}
