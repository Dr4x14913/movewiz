export interface NominatimAddress {
  house_number?: string
  road?: string
  city?: string
  town?: string
  village?: string
  hamlet?: string
  municipality?: string
  postcode?: string
  country?: string
}

export function formatShortAddress(address?: NominatimAddress, fallback = ''): string {
  if (!address) return fallback

  const street = [address.house_number, address.road].filter(Boolean).join(' ').trim()
  const city = address.city || address.town || address.village || address.hamlet || address.municipality || ''

  return [street, city].filter(Boolean).join(', ') || fallback
}