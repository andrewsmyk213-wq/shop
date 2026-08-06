import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createAddress, fetchAddresses } from "../../api/addresses.js";

export const ADDRESSES_QUERY_KEY = ["addresses"];

export function useAddressesQuery() {
  return useQuery({
    queryKey: ADDRESSES_QUERY_KEY,
    queryFn: fetchAddresses,
  });
}

export function useCreateAddressMutation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: createAddress,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ADDRESSES_QUERY_KEY });
    },
  });
}
