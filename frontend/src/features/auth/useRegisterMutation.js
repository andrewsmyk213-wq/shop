import { useMutation, useQueryClient } from "@tanstack/react-query";
import { register } from "../../api/auth.js";
import { mergeGuestCartOnAuth } from "../cart/mergeGuestCartOnAuth.js";

export function useRegisterMutation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: register,
    onSuccess: async (user) => {
      queryClient.setQueryData(["currentUser"], user);
      await mergeGuestCartOnAuth(queryClient);
    },
  });
}
