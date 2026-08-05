import { useMutation, useQueryClient } from "@tanstack/react-query";
import { register } from "../../api/auth.js";

export function useRegisterMutation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: register,
    onSuccess: (user) => {
      queryClient.setQueryData(["currentUser"], user);
    },
  });
}
