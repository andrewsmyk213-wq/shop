import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  addImage,
  createAdminProduct,
  createVariant,
  deleteAdminProduct,
  deleteVariant,
  fetchAdminProduct,
  removeImage,
  reorderImages,
  updateAdminProduct,
  updateVariant,
} from "../../../api/adminProducts.js";

function productQueryKey(productId) {
  return ["admin", "products", "detail", productId];
}

export function useAdminProductQuery(productId) {
  return useQuery({
    queryKey: productQueryKey(productId),
    queryFn: () => fetchAdminProduct(productId),
    enabled: Boolean(productId),
  });
}

function useProductMutation(mutationFn, productId) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn,
    onSuccess: (product) => {
      if (productId) queryClient.setQueryData(productQueryKey(productId), product);
      queryClient.invalidateQueries({ queryKey: ["admin", "products", "list"] });
    },
  });
}

export function useCreateProductMutation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: createAdminProduct,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin", "products", "list"] });
    },
  });
}

export function useUpdateProductMutation(productId) {
  return useProductMutation((payload) => updateAdminProduct(productId, payload), productId);
}

export function useDeleteProductMutation(productId) {
  return useProductMutation(() => deleteAdminProduct(productId), productId);
}

export function useCreateVariantMutation(productId) {
  return useProductMutation((payload) => createVariant(productId, payload), productId);
}

export function useUpdateVariantMutation(productId) {
  return useProductMutation(
    ({ variantId, payload }) => updateVariant(productId, variantId, payload),
    productId
  );
}

export function useDeleteVariantMutation(productId) {
  return useProductMutation((variantId) => deleteVariant(productId, variantId), productId);
}

export function useAddImageMutation(productId) {
  return useProductMutation((payload) => addImage(productId, payload), productId);
}

export function useRemoveImageMutation(productId) {
  return useProductMutation((imageId) => removeImage(productId, imageId), productId);
}

export function useReorderImagesMutation(productId) {
  return useProductMutation((imageIds) => reorderImages(productId, imageIds), productId);
}
